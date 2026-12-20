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

import retry_authorization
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
        # The offline worker UID need not have an NSS entry. Keep the real
        # issuer checks and filesystem ownership checks, but supply a test name.
        self.issuer_lookup = self.enterContext(patch.object(
            retry_authorization, 'pwd', SimpleNamespace(getpwuid=lambda uid:
                SimpleNamespace(pw_name='fixture-owner'))))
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
    def finish_previous_attempt(self,result='ABORTED'):
        old=self.b
        self.runtime.dispatch(self.name)
        self.assertEqual(self.complete(result),'canceled')
        with self.runtime.coordinator.journal.locked(old) as path:
            previous=self.runtime.coordinator.journal.load(path,old)[-1]
        return previous
    def prepare_next_build(self,target=None):
        old=self.b
        b=replace(old,build_number=old.build_number+1,
                  identity=replace(old.identity,target=target or old.identity.target))
        queue_id=self.f.read.data['queueId']+1
        timestamp=self.f.read.data['timestamp']+1
        self.b=b; self.name=name_for(b)
        self.request=dict(iid=b.identity.iid,build=b.build_number,job=b.job,url=b.url,
                          queue_id=queue_id,timestamp=timestamp,agent='victus-android',
                          selected_source=b.identity.source,selected_target=b.identity.target)
        self.f.read.data.update(number=b.build_number,url=b.url,queueId=queue_id,
                                timestamp=timestamp,building=True,result=None)
        self.spool.write(self.name,'request.json',encoded(self.request))
        return b
    def issue_retry_authorization(self,b,previous):
        store=self.runtime.retry_authorizations
        return store.issue(b,previous,
                           confirmation=store.confirmation_phrase(b,previous))
    def test_retry_first_attempt_preserves_dispatch_contract(self):
        starts=[]; original=self.runtime.coordinator.start
        def capture(b,**kwargs):
            starts.append(kwargs)
            return original(b,**kwargs)
        self.runtime.coordinator.start=capture
        self.runtime.dispatch(self.name)
        self.assertEqual(starts,[{}])
        self.assertEqual(len(self.s.calls),1)
        self.assertEqual(self.s.calls[0][1]['state'],'running')
        self.assertEqual(set(json.loads(self.spool.read(self.name,'dispatch.json'))),
                         {'binding','enrollment','metadata'})
        self.assertFalse(self.runtime.retry_authorizations.authorization_root.exists())
    def test_retry_authorized_uses_existing_coordinator_retry(self):
        previous=self.finish_previous_attempt()
        b=self.prepare_next_build()
        authorization=self.issue_retry_authorization(b,previous)
        starts=[]; original=self.runtime.coordinator.start
        def capture(binding,**kwargs):
            starts.append((binding,kwargs))
            return original(binding,**kwargs)
        self.runtime.coordinator.start=capture
        self.runtime.dispatch(self.name)
        self.assertEqual(starts,[(b,{'retry':True})])
        self.assertEqual(len(self.s.calls),3)
        self.assertEqual(self.s.calls[-1][1]['state'],'running')
        self.assertEqual(self.s.calls[-1][1]['pipeline_id'],'7')
        self.assertEqual(self.s.jobs[0]['status'],'canceled')
        self.assertGreater(self.s.jobs[-1]['id'],self.s.jobs[0]['id'])
        dispatch=json.loads(self.spool.read(self.name,'dispatch.json'))
        self.assertEqual(set(dispatch),{'binding','enrollment','metadata'})
        self.assertTrue(self.runtime.retry_authorizations.is_consumed(
            authorization['authorization_id']))
        audit=self.runtime.retry_authorizations.read_consumed(
            authorization['authorization_id'])
        self.assertEqual(audit['candidate']['source_sha'],b.identity.source)
        self.assertEqual(audit['candidate']['target_sha'],b.identity.target)
        self.assertEqual(audit['consumed_binding'],b.exact())
        self.assertEqual(audit['previous']['pipeline_id'],7)
        self.assertFalse(self.runtime.retry_authorizations.pending_path(
            authorization['authorization_id']).exists())
    def test_retry_owner_operation_binds_latest_terminal_journal(self):
        previous=self.finish_previous_attempt()
        b=self.prepare_next_build(target='d'*40)
        store=self.runtime.retry_authorizations
        journal=self.runtime.coordinator.journal
        candidate,prior=store.preview_from_journal(
            journal,project=b.identity.project,mr=b.identity.iid,
            source_sha=b.identity.source,ref=b.ref,target_sha=b.identity.target,
            build_number=b.build_number)
        self.assertEqual(candidate,b)
        self.assertEqual(prior['job_id'],previous['job_id'])
        authorization=store.issue_from_journal(
            journal,project=b.identity.project,mr=b.identity.iid,
            source_sha=b.identity.source,ref=b.ref,target_sha=b.identity.target,
            build_number=b.build_number,
            confirmation=store.confirmation_phrase(candidate,previous))
        self.assertEqual(authorization['previous']['pipeline_id'],7)
    def test_retry_without_owner_authorization_posts_nothing(self):
        previous=self.finish_previous_attempt()
        self.prepare_next_build()
        starts=[]; original=self.runtime.coordinator.start
        def capture(b,**kwargs):
            starts.append(kwargs)
            return original(b,**kwargs)
        self.runtime.coordinator.start=capture
        with self.assertRaises(Rejected): self.runtime.dispatch(self.name)
        self.assertEqual(starts,[])
        self.assertEqual(len(self.s.calls),2)
        self.assertEqual(previous['phase'],'terminal')
        self.assertEqual(self.s.jobs[0]['status'],'canceled')
    def test_retry_pending_attempt_is_not_authorized(self):
        self.runtime.dispatch(self.name)
        with self.runtime.coordinator.journal.locked(self.b) as path:
            pending=self.runtime.coordinator.journal.load(path,self.b)[-1]
        b=self.prepare_next_build()
        with self.assertRaises(Rejected): self.issue_retry_authorization(b,pending)
        with self.assertRaises(Rejected): self.runtime.dispatch(self.name)
        self.assertEqual(len(self.s.calls),1)
        self.assertEqual(self.s.jobs[0]['status'],'running')
    def test_retry_wrong_authorization_identity_posts_nothing(self):
        previous=self.finish_previous_attempt()
        b=self.prepare_next_build()
        wrong=replace(b,identity=replace(b.identity,target='e'*40))
        self.issue_retry_authorization(wrong,previous)
        with self.assertRaises(Rejected): self.runtime.dispatch(self.name)
        self.assertEqual(len(self.s.calls),2)
        self.assertEqual(self.s.jobs[0]['status'],'canceled')
    def test_retry_authorization_replay_is_rejected(self):
        previous=self.finish_previous_attempt()
        b=self.prepare_next_build()
        authorization=self.issue_retry_authorization(b,previous)
        self.runtime.dispatch(self.name)
        with self.assertRaises(Rejected):
            self.runtime.retry_authorizations.consume(b,previous)
        self.assertTrue(self.runtime.retry_authorizations.is_consumed(
            authorization['authorization_id']))
        self.assertEqual(len(self.s.calls),3)
    def test_retry_authorization_competing_consumer_is_blocked(self):
        previous=self.finish_previous_attempt(); b=self.prepare_next_build()
        store=self.runtime.retry_authorizations
        authorization=self.issue_retry_authorization(b,previous)
        with store._locked():
            with self.assertRaises(Rejected): store.consume(b,previous)
        self.assertFalse(store.is_consumed(authorization['authorization_id']))
        self.assertTrue(store.pending_path(authorization['authorization_id']).exists())
        self.assertEqual(len(self.s.calls),2)
    def test_retry_altered_remote_history_posts_nothing(self):
        previous=self.finish_previous_attempt()
        b=self.prepare_next_build()
        authorization=self.issue_retry_authorization(b,previous)
        self.s.jobs[0]['status']='failed'
        with self.assertRaises(Rejected): self.runtime.dispatch(self.name)
        self.assertEqual(len(self.s.calls),2)
        self.assertTrue(self.runtime.retry_authorizations.is_consumed(
            authorization['authorization_id']))
    def test_retry_stale_target_posts_nothing(self):
        previous=self.finish_previous_attempt()
        b=self.prepare_next_build()
        authorization=self.issue_retry_authorization(b,previous)
        self.s.target='f'*40
        with self.assertRaises(Rejected): self.runtime.dispatch(self.name)
        self.assertEqual(len(self.s.calls),2)
        self.assertTrue(self.runtime.retry_authorizations.is_consumed(
            authorization['authorization_id']))
    def test_retry_uncertain_post_is_recovered_without_repost(self):
        previous=self.finish_previous_attempt()
        b=self.prepare_next_build()
        authorization=self.issue_retry_authorization(b,previous)
        self.s.fail='after'
        with self.assertRaises(Rejected): self.runtime.dispatch(self.name)
        self.assertEqual(len(self.s.calls),3)
        self.assertTrue(self.runtime.retry_authorizations.is_consumed(
            authorization['authorization_id']))
        self.s.fail=None
        self.assertEqual(self.runtime.coordinator.recover(b)['phase'],'running')
        self.assertEqual(len(self.s.calls),3)
    def test_retry_request_cannot_supply_authorization(self):
        self.spool.data[self.name,'request.json']=encoded(
            self.request|{'retry_authorization':{'approved':True}})
        with self.assertRaises(Rejected): self.runtime.dispatch(self.name)
        self.assertEqual(self.s.calls,[])
    def test_owner_retry_issuer_requires_an_interactive_terminal(self):
        from types import SimpleNamespace
        import retry_authorization
        args=['issue','--mr',str(self.b.identity.iid),
              '--source-sha',self.b.identity.source,'--ref',self.b.ref,
              '--target-sha',self.b.identity.target,
              '--build-number',str(self.b.build_number+1)]
        with patch('retry_authorization.sys.stdin',
                   SimpleNamespace(isatty=lambda:False)), \
             patch('retry_authorization._trusted_deployment') as trusted:
            with self.assertRaises(Rejected): retry_authorization.main(args)
            trusted.assert_not_called()
    def test_retry_authorization_requires_exact_owner_confirmation(self):
        previous=self.finish_previous_attempt(); b=self.prepare_next_build()
        store=self.runtime.retry_authorizations
        with self.assertRaises(Rejected): store.issue(b,previous,confirmation='yes')
        self.assertFalse(store.authorization_root.exists())
    def test_retry_authorization_expiry_is_enforced(self):
        previous=self.finish_previous_attempt(); b=self.prepare_next_build()
        store=self.runtime.retry_authorizations
        authorization=store.issue(b,previous,
                                  confirmation=store.confirmation_phrase(b,previous),now=1000)
        with self.assertRaises(Rejected): store.consume(b,previous,now=authorization['expires_at'])
        self.assertFalse(store.is_consumed(authorization['authorization_id']))
    def test_retry_authorization_issuer_mismatch_is_rejected(self):
        import json
        previous=self.finish_previous_attempt(); b=self.prepare_next_build()
        store=self.runtime.retry_authorizations
        authorization=store.issue(b,previous,
                                  confirmation=store.confirmation_phrase(b,previous))
        path=store.pending_path(authorization['authorization_id'])
        original=path.read_bytes()
        with patch.object(self.issuer_lookup, 'getpwuid', side_effect=KeyError):
            with self.assertRaisesRegex(Rejected, 'owner host identity unavailable'):
                store.consume(b,previous)
        self.assertEqual(path.read_bytes(),original)
        self.assertFalse(store.is_consumed(authorization['authorization_id']))
        self.assertEqual(len(self.s.calls),2)
        data=json.loads(path.read_text())
        data['issuer']['uid']+=1
        path.write_text(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n')
        path.chmod(0o600)
        with self.assertRaises(Rejected): store.consume(b,previous)
        self.assertFalse(store.is_consumed(authorization['authorization_id']))
    def test_retry_authorization_binds_previous_pipeline_and_job(self):
        import json
        previous=self.finish_previous_attempt(); b=self.prepare_next_build()
        store=self.runtime.retry_authorizations
        authorization=store.issue(b,previous,
                                  confirmation=store.confirmation_phrase(b,previous))
        path=store.pending_path(authorization['authorization_id'])
        data=json.loads(path.read_text())
        data['previous']['pipeline_id']+=1
        data['previous']['job_id']+=1
        path.write_text(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n')
        path.chmod(0o600)
        with self.assertRaises(Rejected): store.consume(b,previous)
        self.assertFalse(store.is_consumed(authorization['authorization_id']))
    def test_retry_authorization_nonprivate_record_is_rejected(self):
        previous=self.finish_previous_attempt(); b=self.prepare_next_build()
        store=self.runtime.retry_authorizations
        authorization=store.issue(b,previous,
                                  confirmation=store.confirmation_phrase(b,previous))
        store.pending_path(authorization['authorization_id']).chmod(0o644)
        with self.assertRaises(Rejected): store.consume(b,previous)
        self.assertFalse(store.is_consumed(authorization['authorization_id']))
    def test_retry_authorization_cannot_be_issued_twice_for_one_build(self):
        previous=self.finish_previous_attempt(); b=self.prepare_next_build()
        store=self.runtime.retry_authorizations
        old_build=previous['binding']['build_number']
        with self.assertRaises(Rejected):
            store.issue(replace(b,build_number=old_build),previous,
                        confirmation=store.confirmation_phrase(
                            replace(b,build_number=old_build),previous))
        store.issue(b,previous,confirmation=store.confirmation_phrase(b,previous))
        with self.assertRaises(Rejected):
            store.issue(b,previous,confirmation=store.confirmation_phrase(b,previous))
        later=replace(b,build_number=b.build_number+1)
        with self.assertRaises(Rejected):
            store.issue(later,previous,confirmation=store.confirmation_phrase(later,previous))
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

    def test_extracts_historical_suite_counts_only_from_pinned_controller(self):
        old=self.store/('b'*40); old.mkdir(mode=0o700)
        old_suites=(1,2,3,4,5,6,7,8,9,10,11)
        source=('SUITES = '+repr(old_suites)+'\n').encode('ascii')
        (old/'ci'/'jenkins').mkdir(mode=0o700,parents=True)
        old_pin=self.seal(old,{'ci/jenkins/controller_authority.py':source})
        current=self.store/('c'*40); current.mkdir(mode=0o700)
        registry=json.dumps({'schema':1,'historical_deployment_sha256s':[old_pin]},
                            sort_keys=True,separators=(',',':')).encode()+b'\n'
        current_pin=self.seal(current,{'live_runtime.py':b'current runtime\n',
                                       'enrollment-pins.json':registry})
        accepted,suites=load_historical_enrollment_pins(
            current,current_pin,include_suites=True)
        self.assertEqual(accepted,frozenset({old_pin}))
        self.assertEqual(suites,{old_pin:old_suites})

        legacy=self.store/('d'*40); legacy.mkdir(mode=0o700)
        legacy_pin=self.seal(legacy,{'live_runtime.py':b'no pinned suite contract\n'})
        current_without_suite=self.store/('e'*40); current_without_suite.mkdir(mode=0o700)
        registry=json.dumps({'schema':1,'historical_deployment_sha256s':[legacy_pin]},
                            sort_keys=True,separators=(',',':')).encode()+b'\n'
        current_pin=self.seal(current_without_suite,
                              {'live_runtime.py':b'current runtime\n',
                               'enrollment-pins.json':registry})
        with self.assertRaises(Rejected):
            load_historical_enrollment_pins(
                current_without_suite,current_pin,include_suites=True)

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
