import base64
from dataclasses import replace
import json
from pathlib import Path
import shutil
import unittest
from unittest.mock import patch

import test_evidence_intake as fixtures
from agent_bridge import run_candidate, stage_retained
from evidence_intake import durable_file
from evidence_transport import receive_evidence
from mr_contract import Rejected
from ordinary_runner import VerifiedJvmFailure
from status_coordinator import Coordinator, Journal, encoded
from test_status_coordinator import Server


class BridgeTest(unittest.TestCase):
    def setUp(self):
        f=fixtures.IntakeTest(); f.setUp(); self.addCleanup(f.doCleanups); self.f=f
        self.root=f.root; self.b=f.b; self.enroll=f.enroll
        self.server=Server()
        self.out=self.root/'output'; self.out.mkdir(mode=0o700)
        self.run=self.out/'ordinary.fixture'
        self.identity=self.root/'identity.json'; durable_file(self.identity,encoded(self.b.identity.__dict__))
        self.meta=self.root/'metadata.json'; durable_file(self.meta,encoded(self.server.snapshot(self.b)['mr']))
        self.config=self.root/'config.json'; durable_file(self.config,b'{}')
        self.stage=self.root/'stage'

    def prepare(self,kind='pass',mode='normal',binding=None,enrollment=None):
        b=binding or self.b; e=enrollment or self.enroll
        def fake(approval,metadata,config,*,on_run):
            self.assertEqual((approval,metadata,config),(self.identity,self.meta,self.config))
            if mode=='operational': raise Rejected('synthetic infrastructure failure')
            self.run.mkdir(mode=0o700)
            if mode=='wrong_path': on_run(self.root); raise AssertionError('unsafe path accepted')
            if mode!='missing_callback': on_run(self.run)
            if mode=='duplicate_callback': on_run(self.run)
            if mode!='missing_receipt': shutil.copytree(self.f.source_fixture(kind),self.run,dirs_exist_ok=True)
            if kind=='android_jvm': raise VerifiedJvmFailure('synthetic JVM failure')
            if mode=='missing_receipt': return {}
            return json.loads((self.run/'receipt.json').read_text())
        with patch('agent_bridge.config_load',return_value={'output_root':self.out}), patch('agent_bridge.execute',side_effect=fake):
            return run_candidate(b,e,self.identity,self.meta,self.config)

    def transfer(self,record):
        plan=stage_retained(record,self.b,self.enroll,self.f.key,self.stage)
        incoming=self.root/'incoming'; incoming.mkdir(mode=0o700)
        data=b''.join(base64.b64decode((self.stage/f'chunk-{i:04d}.b64').read_bytes(),validate=True) for i in range(len(plan['chunks'])))
        durable_file(incoming/'envelope.zip',data); durable_file(incoming/'plan.json',encoded(plan))
        return receive_evidence(self.f.authority,self.b,self.enroll,record.kind,self.f.key,incoming)

    def cycle(self,kind):
        root=self.root/'journal'; root.mkdir(mode=0o700)
        coordinator=Coordinator(Journal(root),self.server,self.server,self.f.authority)
        self.assertEqual(coordinator.start(self.b)['phase'],'running')
        record=self.prepare(kind); self.transfer(record)
        self.f.read.data.update(building=False,result='SUCCESS' if kind=='pass' else 'FAILURE')
        state=coordinator.finish(self.b)['plan']['state']
        self.assertEqual(len(self.server.calls),2)
        return state

    def test_success_cycle(self): self.assertEqual(self.cycle('pass'),'success')
    def test_jvm_failure_cycle(self): self.assertEqual(self.cycle('android_jvm'),'failed')
    def test_operational_failure_no_stage(self):
        with self.assertRaises(Rejected): self.prepare(mode='operational')
        self.assertFalse(self.stage.exists())
    def test_wrong_path(self):
        with self.assertRaises(Rejected): self.prepare(mode='wrong_path')
    def test_missing_callback(self):
        with self.assertRaises(Rejected): self.prepare(mode='missing_callback')
    def test_duplicate_callback(self):
        with self.assertRaises(Rejected): self.prepare(mode='duplicate_callback')
    def test_wrong_identity(self):
        b=replace(self.b,identity=replace(self.b.identity,tree='d'*40))
        with self.assertRaises(Rejected): self.prepare(binding=b,enrollment=self.enroll|{'binding':b.exact()})
    def test_wrong_enrollment(self):
        with self.assertRaises(Rejected): self.prepare(enrollment=self.enroll|{'queue_id':0})
    def test_stage_reject_changed_enrollment_and_key(self):
        record=self.prepare()
        with self.assertRaises(Rejected): stage_retained(record,self.b,self.enroll|{'queue_id':999},self.f.key,self.stage)
        with self.assertRaises(Rejected): stage_retained(record,self.b,self.enroll,b'x',self.stage)
        self.assertFalse(self.stage.exists())
    def test_no_overwrite(self):
        record=self.prepare(); stage_retained(record,self.b,self.enroll,self.f.key,self.stage)
        with self.assertRaises(FileExistsError): stage_retained(record,self.b,self.enroll,self.f.key,self.stage)


if __name__=='__main__': unittest.main(verbosity=2)
