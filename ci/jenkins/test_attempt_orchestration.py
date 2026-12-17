import base64
import json
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from attempt_orchestration import Attempt, RuntimeSelection, AGENT, bind_discovered
from evidence_intake import durable_file
from evidence_transport import stage_evidence
from mr_contract import Identity, PROJECT, Rejected
from status_contract import Binding, OWNER, JOB_ROOT, CONTEXT
from status_coordinator import Coordinator, Journal, encoded
import test_controller_authority as fixtures
import test_mr_contract as git_fixtures
from test_controller_authority import FakeReader
from test_status_coordinator import Server


class AttemptTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.control = self.root/'control'; self.control.mkdir(mode=0o700)
        self.journal = self.root/'journal'; self.journal.mkdir(mode=0o700)
        self.b = Binding(Identity(PROJECT,19,OWNER,'a'*40,'b'*40,'c'*40),'feat/19-fixture',2,123)
        self.selection = RuntimeSelection(self.b.job,self.b.build_number,AGENT,self.b.url)
        self.build = FakeReader(self.b)
        self.server = Server()
        self.a = self.attempt()
        self.bridge_calls = 0

    def attempt(self, selection=None):
        return Attempt(self.control,self.build,'e'*64,self.server,self.b,selection or self.selection)

    def coordinator(self):
        # Only the existing in-memory fake is a publisher in these tests.
        return Coordinator(Journal(self.journal),self.server,self.server,self.a.authority)

    def bridge(self,b,enrollment,kind,key):
        self.bridge_calls += 1
        self.assertEqual(len(key),32)
        f = fixtures.ControllerTest(); f.setUp(); self.addCleanup(f.doCleanups)
        if kind == 'pass': f.success()
        else: f.failure()
        stage = self.root/'stage'
        p = stage_evidence(stage,f.retained,b,enrollment,kind,key)
        incoming = self.root/'incoming'; incoming.mkdir(mode=0o700)
        payload = b''.join(base64.b64decode((stage/f'chunk-{i:04d}.b64').read_bytes(),validate=True)
                           for i in range(len(p['chunks'])))
        durable_file(incoming/'envelope.zip',payload)
        durable_file(incoming/'plan.json',encoded(p))
        return incoming

    def running(self):
        p = self.a.prepare()
        self.assertEqual(p['state'],'running'); self.assertEqual(self.server.calls,[])
        c = self.coordinator(); row = c.start(self.b)
        self.assertEqual(p['state'],row['plan']['state'])
        return c,row

    def finish(self,kind,outcome,state):
        c,row = self.running()
        self.a.transfer(kind,self.bridge)
        self.build.data.update(building=False,result=outcome)
        n = len(self.server.calls)
        plan = self.a.terminal_plan(row['job_id'],row['pipeline_id'])
        self.assertEqual(plan['state'],state)
        self.assertEqual(len(self.server.calls),n)
        self.assertEqual(c.finish(self.b)['plan'],plan)
        self.assertEqual(c.recover(self.b)['plan'],plan)
        self.assertEqual(len(self.server.calls),2)

    def test_success(self): self.finish('pass','SUCCESS','success')
    def test_jvm_failure(self): self.finish('android_jvm','FAILURE','failed')

    def test_operational_failure(self):
        c,row = self.running()
        self.build.data.update(building=False,result='ABORTED')
        self.assertEqual(self.a.terminal_plan(row['job_id'],row['pipeline_id'])['state'],'canceled')
        self.assertEqual(c.finish(self.b)['plan']['state'],'canceled')

    def test_missing_success_proof(self):
        _,row = self.running(); self.build.data.update(building=False,result='SUCCESS')
        with self.assertRaises(Rejected): self.a.terminal_plan(row['job_id'],row['pipeline_id'])

    def test_running_not_terminal(self):
        _,row = self.running()
        with self.assertRaises(Rejected): self.a.terminal_plan(row['job_id'],row['pipeline_id'])

    def test_wrong_runtime(self):
        for kw in ({'job':'Pilot'},{'agent':'other'},{'build_number':3},{'build_url':'wrong'}):
            with self.subTest(kw=kw), self.assertRaises(Rejected): self.attempt(replace(self.selection,**kw))

    def test_closed_before_enrollment(self):
        self.server.closed = True
        with self.assertRaises(Rejected): self.a.prepare()
        self.assertEqual(list(self.control.iterdir()),[])

    def test_closed_before_dispatch(self):
        self.a.prepare(); self.server.closed = True
        with self.assertRaises(Rejected): self.a.transfer('pass',self.bridge)
        self.assertEqual(self.bridge_calls,0)

    def test_closed_after_dispatch(self):
        self.a.prepare()
        def close_mr(*args):
            p = self.bridge(*args); self.server.closed = True; return p
        with self.assertRaises(Rejected): self.a.transfer('pass',close_mr)
        self.assertFalse((self.control/'MR-19-2/intake-claimed').exists())

    def test_target_changed(self):
        self.a.prepare(); self.server.target = 'f'*40
        with self.assertRaises(Rejected): self.a.transfer('pass',self.bridge)
        self.assertEqual(self.bridge_calls,0)

    def test_one_shot(self):
        self.a.prepare(); self.a.transfer('pass',self.bridge)
        with self.assertRaises(Rejected): self.a.transfer('pass',self.bridge)
        with self.assertRaises(FileExistsError): self.attempt().prepare()
        self.assertEqual(self.bridge_calls,1)

    def test_interrupted_bridge(self):
        self.a.prepare()
        def fail(*args): raise OSError('synthetic interruption')
        with self.assertRaises(OSError): self.a.transfer('pass',fail)
        self.assertEqual(self.a.phase,'blocked')
        with self.assertRaises(Rejected): self.a.transfer('pass',self.bridge)
        with self.assertRaises(FileExistsError): self.attempt().prepare()

    def test_key_not_retained_by_session(self):
        self.a.prepare()
        key = b'k'*32
        with patch('attempt_orchestration.secrets.token_bytes',return_value=key) as make:
            self.a.transfer('pass',self.bridge)
        make.assert_called_once_with(32)
        self.assertNotIn(key,self.a.__dict__.values())
        for path in self.control.rglob('*'):
            if path.is_file(): self.assertNotIn(key,path.read_bytes())

    def test_tampered_bridge(self):
        self.a.prepare()
        def bad(*args):
            root = self.bridge(*args); p = root/'envelope.zip'; p.write_bytes(p.read_bytes()+b'x'); return root
        with self.assertRaises(Rejected): self.a.transfer('pass',bad)
        self.assertEqual(self.a.phase,'blocked')
        self.assertFalse((self.control/'MR-19-2/intake-claimed').exists())

    def test_disabled_plan(self):
        p = json.loads(Path(__file__).with_name('multibranch-plan.json').read_text())
        self.assertEqual((p['project_id'],p['job_root'],p['agent'],p['status_context']),
                         (PROJECT,JOB_ROOT,AGENT,CONTEXT))
        self.assertEqual(p['target'],'develop')
        for name in ('enabled','indexing_enabled','webhook_enabled','periodic_trigger_enabled',
                     'automatic_builds_enabled','automatic_status_publication_enabled',
                     'candidate_pipeline_allowed','forks_allowed','credentials_bound','automatic_merge_enabled',
                     'owner_note_required','merge_approval_required_for_ci'):
            self.assertIs(p[name],False)
        for name in ('trusted_controller_definition_required','deployment_pin_required','automatic_ci_target','merge_approval_target','pipeline_success_for_merge_target'):
            self.assertIs(p[name],True)

    def test_existing_pipeline(self):
        self.server.post(self.b,{'state':'running'},None)
        with self.assertRaises(Rejected): self.a.prepare()
        self.assertEqual(list(self.control.iterdir()),[])

    def test_uncertain_status_recovery(self):
        self.a.prepare(); c = self.coordinator(); self.server.fail = 'after'
        with self.assertRaises(Rejected): c.start(self.b)
        self.server.fail = None
        self.assertEqual(c.recover(self.b)['phase'],'running')
        self.assertEqual(len(self.server.calls),1)


    def discovery(self, path='app/src/main/java/X.kt'):
        f = git_fixtures.ContractTest(); f.setUp(); self.addCleanup(f.doCleanups)
        repo, identity = f.fixture_repo(path)
        identity = replace(identity, owner=OWNER)
        mr = f.metadata | dict(author={'id': OWNER}, sha=identity.source,
            diff_refs=dict(head_sha=identity.source, base_sha=identity.target, start_sha=identity.target))
        expected = Binding(identity, mr['source_branch'], 2, 123)
        selection = RuntimeSelection(expected.job,2,AGENT,expected.url)
        return repo, mr, expected, selection

    def test_discovery_automatic_identity(self):
        repo,mr,b,selection = self.discovery()
        found,report = bind_discovered(repo,mr,b.identity.source,b.identity.target,selection,123)
        self.assertEqual(found,b)
        self.assertEqual(report,dict(changed_paths=['app/src/main/java/X.kt'],changed_lines=1))
        self.assertNotIn('note_id',found.exact())

    def test_discovery_approval_independent(self):
        repo,mr,b,selection = self.discovery()
        for approved in (False,True):
            found,_ = bind_discovered(repo,mr|{'approved':approved},b.identity.source,b.identity.target,selection,123)
            self.assertEqual(found,b)

    def test_discovery_stale_refs(self):
        repo,mr,b,selection = self.discovery()
        for source,target in (('d'*40,b.identity.target),(b.identity.source,'d'*40)):
            with self.assertRaises(Rejected): bind_discovered(repo,mr,source,target,selection,123)

    def test_discovery_ineligible(self):
        repo,mr,b,selection = self.discovery()
        for change in (dict(source_project_id=2),dict(author={'id':1}),dict(draft=True),dict(state='closed')):
            with self.assertRaises(Rejected):
                bind_discovered(repo,mr|change,b.identity.source,b.identity.target,selection,123)

    def test_discovery_sensitive_diff(self):
        repo,mr,b,selection = self.discovery('tools/validate')
        with self.assertRaises(Rejected):
            bind_discovered(repo,mr,b.identity.source,b.identity.target,selection,123)

    def test_discovery_wrong_runtime_or_publisher(self):
        repo,mr,b,selection = self.discovery()
        for selected,publisher in ((replace(selection,agent='other'),123),(selection,OWNER)):
            with self.assertRaises(Rejected):
                bind_discovered(repo,mr,b.identity.source,b.identity.target,selected,publisher)

    def test_approval_changes_do_not_block_ci(self):
        self.server.approved=False
        c,row = self.running()
        self.server.approved=True
        self.a.transfer('pass',self.bridge)
        self.server.approved=False
        self.build.data.update(building=False,result='SUCCESS')
        self.assertEqual(self.a.terminal_plan(row['job_id'],row['pipeline_id'])['state'],'success')
        self.assertEqual(c.finish(self.b)['plan']['state'],'success')


if __name__ == '__main__': unittest.main(verbosity=2)
