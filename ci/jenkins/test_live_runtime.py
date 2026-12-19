"""Synthetic host dispatcher/observer cycles with real journal and HMAC intake."""
import base64
from dataclasses import replace
import subprocess
import tempfile
from pathlib import Path
import hashlib
import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from evidence_intake import export_evidence
from evidence_transport import stage_payload
from live_runtime import (DockerSpool, Runtime, request_identity, name_for, match_selected,
                          load_historical_enrollment_pins, MIN_FREE)
from live_agent import dispatch as agent_dispatch, run as agent_run
from evidence_intake import durable_file
from mr_contract import Rejected
from status_coordinator import encoded
from test_status_coordinator import Server
import test_evidence_intake as fixtures


class Spool:
    def __init__(self): self.data={}; self.archived=set()
    def archive_exists(self,name): return name in self.archived
    def free_bytes(self): return MIN_FREE*2
    def archive(self,name):
        if name in self.archived: raise Rejected('duplicate archive')
        self.archived.add(name)
        self.data={k:v for k,v in self.data.items() if k[0]!=name}
    def names(self): return sorted({n for n,_ in self.data})
    def read(self,name,field): return self.data.get((name,field))
    def write(self,name,field,data):
        if (name,field) in self.data: raise FileExistsError(field)
        self.data[name,field]=data
    def retire_key(self,name): self.data.pop((name,'key.b64'),None)


class RuntimeTest(unittest.TestCase):
    def setUp(self):
        # Synthetic dispatcher tests must not depend on the sandbox tmpfs size.
        self.disk_usage=self.enterContext(patch('live_runtime.shutil.disk_usage',
                                               return_value=SimpleNamespace(free=2*MIN_FREE)))
        self.f=fixtures.IntakeTest(); self.f.setUp(); self.addCleanup(self.f.doCleanups)
        self.b=self.f.b; self.name=name_for(self.b); self.s=Server(); self.spool=Spool()
        self.root=self.f.root/'live'; self.root.mkdir(mode=0o700)
        for name in ('authority','journal','claims'): (self.root/name).mkdir(mode=0o700)
        self.request=dict(iid=self.b.identity.iid,build=self.b.build_number,job=self.b.job,url=self.b.url,
                          queue_id=self.f.read.data['queueId'],timestamp=self.f.read.data['timestamp'],agent='victus-android',selected_source=self.b.identity.source,selected_target=self.b.identity.target)
        self.spool.write(self.name,'request.json',encoded(self.request))
        self.runtime=Runtime(self.root,self.spool,self.s,self.s,self.s,self.f.read,self.f.pin,select=self.select)
    def select(self,reader,discovery,build_reader,name,request,root):
        self.assertEqual((name,request,root),(self.name,self.request,self.root))
        return self.b,self.s.snapshot(self.b)['mr']
    def ready(self,kind): self.spool.write(self.name,'result-ready.json',encoded({'kind':kind}))
    def send(self,kind,tampered=False):
        self.ready(kind); self.runtime.progress(self.name)
        key=base64.b64decode(self.spool.read(self.name,'key.b64'),validate=True)
        self.spool.retire_key(self.name)
        b,e=self.runtime.binding(self.name)
        payload,mac=export_evidence(self.f.source_fixture(kind),b,e,kind,key)
        plan=stage_payload(self.f.root/'staged',payload,mac)
        self.spool.write(self.name,'received/plan.json',encoded(plan))
        self.spool.write(self.name,'received/envelope.zip',payload+(b'x' if tampered else b''))
    def complete(self,result):
        self.f.read.data.update(building=False,result=result)
        self.runtime.observe(self.name)
        self.assertEqual(len(self.s.calls),2)
        return self.s.calls[-1][1]['state']
    def test_success(self):
        self.runtime.dispatch(self.name); self.send('pass'); self.runtime.progress(self.name)
        self.assertIsNotNone(self.spool.read(self.name,'intake.ok')); self.assertEqual(self.complete('SUCCESS'),'success')
    def test_jvm_failure(self):
        self.runtime.dispatch(self.name); self.send('android_jvm'); self.runtime.progress(self.name)
        self.assertEqual(self.complete('FAILURE'),'failed')
    def test_aborted_before_ready(self):
        self.runtime.dispatch(self.name); self.assertEqual(self.complete('ABORTED'),'canceled')
        self.assertIsNone(self.spool.read(self.name,'key.b64'))
    def test_key_only_after_ready(self):
        self.runtime.dispatch(self.name); self.runtime.progress(self.name)
        self.assertIsNone(self.spool.read(self.name,'key.b64')); self.ready('pass'); self.runtime.progress(self.name)
        self.assertEqual(len(self.spool.read(self.name,'key.b64')),44)
    def test_duplicate_dispatch(self):
        self.runtime.dispatch(self.name)
        with self.assertRaises(Rejected): self.runtime.dispatch(self.name)
        self.assertEqual(len(self.s.calls),1)
    def test_bad_request(self):
        with self.assertRaises(Rejected): request_identity(self.name,self.request|{'agent':'other'})
    def test_selected_source_changed(self):
        with self.assertRaises(Rejected): match_selected(self.request,'f'*40,self.b.identity.target)
    def test_selected_target_changed(self):
        with self.assertRaises(Rejected): match_selected(self.request,self.b.identity.source,'f'*40)
    def test_missing_selected_revision(self):
        data=dict(self.request); del data['selected_source']
        with self.assertRaises(Rejected): request_identity(self.name,data)
    def test_selected_identity_differs(self):
        self.spool.data[self.name,'request.json']=encoded(self.request|{'selected_source':'f'*40})
        self.runtime.select=lambda *args: (self.b,self.s.snapshot(self.b)['mr'])
        with self.assertRaises(Rejected): self.runtime.dispatch(self.name)
        self.assertEqual(self.s.calls,[])
    def test_archive_completed(self):
        self.runtime.dispatch(self.name); self.send('pass'); self.runtime.progress(self.name)
        self.complete('SUCCESS'); self.runtime.retire_completed_spool(self.name)
        self.assertIn(self.name,self.spool.archived); self.assertIsNotNone(self.runtime.binding(self.name))
        self.runtime.tick(); self.assertEqual(len(self.s.calls),2)
    def test_archive_active_preserved(self):
        self.runtime.dispatch(self.name); self.runtime.retire_completed_spool(self.name)
        self.assertNotIn(self.name,self.spool.archived)
    def test_low_disk_blocks_dispatch(self):
        # Exercise host and controller reserves independently, including the boundary.
        for host,controller in ((MIN_FREE-1,2*MIN_FREE),(2*MIN_FREE,MIN_FREE-1)):
            with self.subTest(host=host,controller=controller):
                self.disk_usage.return_value=SimpleNamespace(free=host)
                self.spool.free_bytes=lambda: controller
                with self.assertRaisesRegex(Rejected,'runtime storage below reserve'):
                    self.runtime.dispatch(self.name)
                self.assertEqual(self.s.calls,[])
                self.assertFalse((self.root/'claims'/self.name).exists())
        self.disk_usage.return_value=SimpleNamespace(free=MIN_FREE)
        self.spool.free_bytes=lambda: MIN_FREE
        self.runtime.dispatch(self.name)
        self.assertEqual(len(self.s.calls),1)
    def test_tampered_transfer(self):
        self.runtime.dispatch(self.name); self.send('pass',tampered=True)
        with self.assertRaises((ValueError,OSError)): self.runtime.progress(self.name)
        self.assertIsNone(self.spool.read(self.name,'intake.ok')); self.assertNotIn(self.name,self.runtime.keys)
    def test_stale_target_before_key(self):
        self.runtime.dispatch(self.name); self.ready('pass'); self.s.target='d'*40
        with self.assertRaises(Rejected): self.runtime.progress(self.name)
        self.assertIsNone(self.spool.read(self.name,'key.b64'))
    def test_lost_key_not_reissued(self):
        self.runtime.dispatch(self.name); self.ready('pass'); self.runtime.progress(self.name)
        self.runtime.keys.clear(); self.spool.retire_key(self.name)
        self.runtime.tick(); self.assertIsNotNone(self.spool.read(self.name,'blocked'))
        self.assertIsNone(self.spool.read(self.name,'key.b64'))
    def test_uncertain_start_recovers_without_repost(self):
        self.s.fail='after'
        with self.assertRaises(Rejected): self.runtime.dispatch(self.name)
        self.s.fail=None; self.assertEqual(self.complete('FAILURE'),'canceled')
    def test_uncertain_finish_recovers_without_repost(self):
        self.runtime.dispatch(self.name); self.f.read.data.update(building=False,result='ABORTED'); self.s.fail='after'
        with self.assertRaises(Rejected): self.runtime.observe(self.name)
        self.s.fail=None; self.runtime.observe(self.name); self.assertEqual(len(self.s.calls),2)
    def test_unclassified_result_rejected(self):
        self.runtime.dispatch(self.name); self.ready('invented')
        with self.assertRaises(Rejected): self.runtime.progress(self.name)
        self.assertIsNone(self.spool.read(self.name,'key.b64'))


    def agent_fixture(self,publisher=45689356):
        b=replace(self.b,publisher_id=publisher); root=self.f.root/'agent-cli'/self.name
        root.parent.mkdir(mode=0o700); root.mkdir(mode=0o700)
        e=self.f.enroll|{'binding':b.exact()}
        durable_file(root/'dispatch.json',encoded({'binding':b.exact(),'enrollment':e,'metadata':self.s.snapshot(b)['mr']}))
        return root,b
    def test_agent_dispatch(self):
        root,b=self.agent_fixture(); self.assertEqual(agent_dispatch(root)[0],b)
    def test_agent_reject_wrong_publisher(self):
        root,_=self.agent_fixture(123)
        with self.assertRaises(Rejected): agent_dispatch(root)
    def test_agent_reject_key_before_runner(self):
        root,_=self.agent_fixture(); durable_file(root/'key.b64',base64.b64encode(b'k'*32))
        with self.assertRaises(Rejected): agent_run(root,root/'unneeded-config.json')


class EnrollmentPinRegistryTest(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.store=Path(temp.name)/'inkscroller-ci-deployments'
        self.store.mkdir(mode=0o700)

    @staticmethod
    def seal(root, files):
        lines=[]
        for name,data in sorted(files.items()):
            path=root/name; path.write_bytes(data); path.chmod(0o400)
            lines.append(f'{hashlib.sha256(data).hexdigest()}  {name}\n')
        manifest=''.join(lines).encode('ascii')
        path=root/'SHA256SUMS'; path.write_bytes(manifest); path.chmod(0o400)
        return hashlib.sha256(manifest).hexdigest()

    def test_accepts_history_only_from_manifest_pinned_archives(self):
        old=self.store/('b'*40); old.mkdir(mode=0o700)
        old_pin=self.seal(old,{'live_runtime.py':b'old trusted runtime\n'})
        current=self.store/('c'*40); current.mkdir(mode=0o700)
        registry=json.dumps({'schema':1,'historical_deployment_sha256s':[old_pin]},sort_keys=True,separators=(',',':')).encode()+b'\n'
        current_pin=self.seal(current,{'live_runtime.py':b'new trusted runtime\n','enrollment-pins.json':registry})
        self.assertEqual(load_historical_enrollment_pins(current,current_pin),frozenset({old_pin}))

    def test_current_only_package_without_registry_is_backward_compatible(self):
        current=self.store/('c'*40); current.mkdir(mode=0o700)
        current_pin=self.seal(current,{'live_runtime.py':b'current runtime\n'})
        self.assertEqual(load_historical_enrollment_pins(current,current_pin),frozenset())

    def test_rejects_unavailable_historical_pin(self):
        current=self.store/('c'*40); current.mkdir(mode=0o700)
        registry=json.dumps({'schema':1,'historical_deployment_sha256s':['d'*64]},sort_keys=True,separators=(',',':')).encode()+b'\n'
        current_pin=self.seal(current,{'live_runtime.py':b'current runtime\n','enrollment-pins.json':registry})
        with self.assertRaises(Rejected):
            load_historical_enrollment_pins(current,current_pin)

    def test_rejects_registry_not_covered_by_active_manifest(self):
        old=self.store/('b'*40); old.mkdir(mode=0o700)
        old_pin=self.seal(old,{'live_runtime.py':b'old trusted runtime\n'})
        current=self.store/('c'*40); current.mkdir(mode=0o700)
        registry=json.dumps({'schema':1,'historical_deployment_sha256s':[old_pin]},sort_keys=True,separators=(',',':')).encode()+b'\n'
        current_pin=self.seal(current,{'live_runtime.py':b'new trusted runtime\n','enrollment-pins.json':registry})
        path=current/'enrollment-pins.json'; path.chmod(0o600); path.write_bytes(b'{}\n'); path.chmod(0o400)
        with self.assertRaises(Rejected):
            load_historical_enrollment_pins(current,current_pin)

    def test_rejects_tampered_active_manifest(self):
        current=self.store/('c'*40); current.mkdir(mode=0o700)
        current_pin=self.seal(current,{'live_runtime.py':b'current runtime\n'})
        manifest=current/'SHA256SUMS'; manifest.chmod(0o600)
        manifest.write_bytes(manifest.read_bytes()+b'# tampered\n'); manifest.chmod(0o400)
        with self.assertRaises(Rejected):
            load_historical_enrollment_pins(current,current_pin)

    def test_rejects_registry_symlink_even_when_target_bytes_match(self):
        old=self.store/('b'*40); old.mkdir(mode=0o700)
        old_pin=self.seal(old,{'live_runtime.py':b'old trusted runtime\n'})
        current=self.store/('c'*40); current.mkdir(mode=0o700)
        registry=json.dumps({'schema':1,'historical_deployment_sha256s':[old_pin]},sort_keys=True,separators=(',',':')).encode()+b'\n'
        current_pin=self.seal(current,{'live_runtime.py':b'new trusted runtime\n','enrollment-pins.json':registry})
        path=current/'enrollment-pins.json'
        path.unlink()
        target=self.store/'external-enrollment-pins.json'
        target.write_bytes(registry); target.chmod(0o400)
        path.symlink_to(target)
        with self.assertRaises(Rejected):
            load_historical_enrollment_pins(current,current_pin)

    def test_rejects_retained_manifest_path_escape(self):
        old=self.store/('b'*40); old.mkdir(mode=0o700)
        escaped=self.store/'escaped.txt'; escaped.write_bytes(b'outside retained deployment\n')
        old_manifest=(f'{hashlib.sha256(escaped.read_bytes()).hexdigest()}  ../escaped.txt\n').encode('ascii')
        manifest=old/'SHA256SUMS'; manifest.write_bytes(old_manifest); manifest.chmod(0o400)
        old_pin=hashlib.sha256(old_manifest).hexdigest()
        current=self.store/('c'*40); current.mkdir(mode=0o700)
        registry=json.dumps({'schema':1,'historical_deployment_sha256s':[old_pin]},sort_keys=True,separators=(',',':')).encode()+b'\n'
        current_pin=self.seal(current,{'live_runtime.py':b'current runtime\n','enrollment-pins.json':registry})
        before={p.name:p.read_bytes() for p in current.iterdir()}
        with self.assertRaises(Rejected):
            load_historical_enrollment_pins(current,current_pin)
        self.assertEqual({p.name:p.read_bytes() for p in current.iterdir()},before)

    def test_rejects_malformed_and_duplicate_history_pins(self):
        for index,pins in enumerate((['not-a-sha256'],['d'*64,'d'*64])):
            with self.subTest(pins=pins):
                current=self.store/(f'{index+1:040x}'); current.mkdir(mode=0o700)
                registry=json.dumps({'schema':1,'historical_deployment_sha256s':pins},sort_keys=True,separators=(',',':')).encode()+b'\n'
                current_pin=self.seal(current,{'live_runtime.py':b'current runtime\n','enrollment-pins.json':registry})
                before={p.name:p.read_bytes() for p in current.iterdir()}
                with self.assertRaises(Rejected):
                    load_historical_enrollment_pins(current,current_pin)
                self.assertEqual({p.name:p.read_bytes() for p in current.iterdir()},before)


class LocalSpool(DockerSpool):
    """Same fixed shell commands, no Docker or real credentials."""
    def __init__(self,root): self.root=root
    def call(self,script,*args,data=None,missing=False,cap=1024**2):
        p=subprocess.run(['/bin/sh','-c',self.PREFIX+script,'ink-spool',str(self.root),*args],input=data,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=10)
        if missing and p.returncode==4: return None
        if p.returncode!=0 or len(p.stdout)>cap: raise Rejected('spool rejected')
        return p.stdout


class SpoolTest(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.root=Path(t.name)/'active'; self.root.mkdir(mode=0o700); (self.root.parent/'active-archive').mkdir(mode=0o700)
        self.name='MR-19-2'; self.run=self.root/self.name; self.run.mkdir(mode=0o700); self.spool=LocalSpool(self.root)
    def test_atomic_write_no_overwrite(self):
        self.assertEqual(self.spool.names(),[self.name]); self.assertIsNone(self.spool.read(self.name,'dispatch.json'))
        self.spool.write(self.name,'dispatch.json',b'{}')
        with self.assertRaises(Rejected): self.spool.write(self.name,'dispatch.json',b'changed')
        self.assertEqual(self.spool.read(self.name,'dispatch.json'),b'{}')
    def test_reject_symlink(self):
        (self.run/'request.json').symlink_to('/dev/null')
        with self.assertRaises(Rejected): self.spool.read(self.name,'request.json')
    def test_archive_atomic_preserves_request(self):
        self.spool.write(self.name,'dispatch.json',b'{}')
        self.spool.archive(self.name)
        self.assertTrue(self.spool.archive_exists(self.name)); self.assertEqual(self.spool.names(),[])
        self.assertEqual((self.root.parent/'active-archive'/self.name/'dispatch.json').read_bytes(),b'{}')
    def test_archive_refuses_key(self):
        self.spool.write(self.name,'key.b64',b'k'*44)
        with self.assertRaises(Rejected): self.spool.archive(self.name)
        self.assertFalse(self.spool.archive_exists(self.name))
    def test_key_retirement(self):
        self.spool.write(self.name,'key.b64',b'k'*44); self.spool.retire_key(self.name)
        self.spool.retire_key(self.name); self.assertIsNone(self.spool.read(self.name,'key.b64'))


if __name__=='__main__': unittest.main(verbosity=2)
