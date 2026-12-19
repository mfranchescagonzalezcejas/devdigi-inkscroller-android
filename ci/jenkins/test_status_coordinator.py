import copy
import json
from pathlib import Path
import tempfile
import unittest
from dataclasses import replace

from mr_contract import Identity, PROJECT, Rejected
from status_contract import Binding, OWNER, CONTEXT, GATES, StatusTransport
from status_coordinator import Coordinator, Journal
from test_status_contract import FakeOpener


class Server:
    """Synthetic GitLab; no real HTTP, credentials or Jenkins."""
    def __init__(self):
        self.jobs,self.pipes,self.calls = [],[],[]
        self.fail = None
        self.closed = False
        self.approved = False
        self.source = None
        self.target = None
        self.extra = False
        self.author = 123

    def snapshot(self,b):
        i = b.identity
        source = self.source or i.source
        mr = dict(project_id=PROJECT,source_project_id=PROJECT,target_project_id=PROJECT,
                  iid=i.iid,state='closed' if self.closed else 'opened',draft=False,author={'id':OWNER},target_branch='develop',
                  approved=self.approved,
                  source_branch=b.ref,sha=source,
                  diff_refs=dict(head_sha=source,base_sha=i.target,start_sha=i.target))
        if self.pipes: mr['head_pipeline'] = self.pipes[0].copy()
        return dict(mr=mr,source_tip=source,target_tip=self.target or i.target)

    def current_user(self): return {'id':self.author}

    def status_inventory(self,b):
        return copy.deepcopy(self.jobs),copy.deepcopy(self.pipes)

    def post(self,b,plan,expected):
        self.calls.append((b.exact(),plan.copy(),expected))
        if self.fail == 'before': raise Rejected('synthetic uncertain POST')
        state = plan['state']
        if not self.pipes:
            self.pipes.append(dict(id=7,project_id=PROJECT,sha=b.identity.source,ref=b.ref,
                                   source='external',status='running'))
        if state == 'running':
            job = dict(id=8+len(self.jobs),pipeline_id=7,sha=b.identity.source,ref=b.ref,
                       name=CONTEXT,target_url=b.url,status=state,author={'id':b.publisher_id},allow_failure=False)
            self.jobs.append(job)
        else:
            job = self.jobs[-1]
            assert job['id'] == expected
            job['status'] = state
        self.pipes[0]['status'] = state
        if self.fail == 'after': raise Rejected('synthetic uncertain POST')
        if self.fail == 'close': self.closed = True
        if self.fail == 'wrong-response': return {'id':999}
        return job.copy()


class Authority:
    def __init__(self):
        self.result = None
        self.kind = 'success'
        self.bad_binding = False
        self.changed_proof = False

    def record(self,b):
        return dict(binding=(replace(b,build_number=b.build_number+1) if self.bad_binding else b).exact(),
                    building=self.result is None,result=self.result)

    def evidence(self,b):
        if self.kind == 'failure':
            return dict(binding=b.exact(),kind='controller-verified-candidate-failure-v1',
                        failure='android_jvm',service_cleanup=True,cache_integrity=True)
        if self.kind == 'unknown': return None
        if self.kind == 'incomplete': return {'result':'DIAGNOSTIC_PASS'}
        return dict(binding=b.exact(),kind='controller-verified-pass-v1',complete=True,
                    gates=dict.fromkeys(GATES,True),manifest_sha256=('f' if self.changed_proof else 'e')*64)


class CoordinatorTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name); self.journal = Journal(self.root)
        self.b = Binding(Identity(PROJECT,19,OWNER,'a'*40,'b'*40,'c'*40),'feat/19-fixture',2,123)
        self.s = Server(); self.a = Authority()
        self.c = Coordinator(self.journal,self.s,self.s,self.a)

    def rows(self):
        with self.journal.locked(self.b) as path:
            return self.journal.load(path,self.b)

    def restart(self):
        return Coordinator(Journal(self.root),self.s,self.s,self.a)

    def complete(self,result='SUCCESS',kind='success'):
        self.c.start(self.b)
        self.a.result,self.a.kind = result,kind
        return self.c.finish(self.b)

    def test_success_and_restart(self):
        self.assertEqual(self.c.start(self.b)['phase'],'running')
        self.a.result = 'SUCCESS'
        row = self.restart().finish(self.b)
        self.assertEqual(row['plan']['state'],'success')
        self.assertEqual(row['phase'],'terminal')
        self.assertEqual(self.restart().recover(self.b),row)
        self.assertEqual(len(self.s.calls),2)

    def test_candidate_failure(self):
        self.assertEqual(self.complete('FAILURE','failure')['plan']['state'],'failed')

    def test_operational_failure(self):
        self.assertEqual(self.complete('FAILURE','unknown')['plan']['state'],'canceled')

    def test_incomplete_success(self):
        self.c.start(self.b); self.a.result='SUCCESS'; self.a.kind='incomplete'
        with self.assertRaises(Rejected): self.c.finish(self.b)
        self.assertEqual(self.rows()[-1]['phase'],'running')
        self.assertEqual(len(self.s.calls),1)

    def test_start_uncertain_landed(self):
        self.s.fail='after'
        with self.assertRaises(Rejected): self.c.start(self.b)
        self.assertEqual(self.rows()[-1]['phase'],'start_intent')
        self.s.fail=None
        self.assertEqual(self.restart().recover(self.b)['phase'],'running')
        self.assertEqual(len(self.s.calls),1)

    def test_start_uncertain_missing(self):
        self.s.fail='before'
        with self.assertRaises(Rejected): self.c.start(self.b)
        self.s.fail=None
        with self.assertRaises(Rejected): self.restart().recover(self.b)
        with self.assertRaises(Rejected): self.restart().start(self.b)
        self.assertEqual(len(self.s.calls),1)

    def test_terminal_uncertain_landed(self):
        self.c.start(self.b); self.a.result='SUCCESS'; self.s.fail='after'
        with self.assertRaises(Rejected): self.c.finish(self.b)
        self.assertEqual(self.rows()[-1]['phase'],'finish_intent')
        self.s.fail=None
        self.assertEqual(self.restart().recover(self.b)['phase'],'terminal')
        self.assertEqual(len(self.s.calls),2)

    def test_terminal_uncertain_missing(self):
        self.c.start(self.b); self.a.result='SUCCESS'; self.s.fail='before'
        with self.assertRaises(Rejected): self.c.finish(self.b)
        self.s.fail=None
        with self.assertRaises(Rejected): self.restart().recover(self.b)
        with self.assertRaises(Rejected): self.restart().finish(self.b)
        self.assertEqual(len(self.s.calls),2)

    def test_mr_closed_after_post(self):
        self.s.fail='close'
        with self.assertRaises(Rejected): self.c.start(self.b)
        with self.assertRaises(Rejected): self.restart().recover(self.b)
        self.assertEqual(self.rows()[-1]['phase'],'start_intent')
        self.assertEqual(len(self.s.calls),1)

    def test_changed_target_before_finish(self):
        self.c.start(self.b); self.a.result='SUCCESS'; self.s.target='d'*40
        row=self.c.finish(self.b)
        self.assertEqual(row['phase'],'terminal')
        self.assertEqual(row['plan']['state'],'canceled')
        self.assertEqual(self.s.calls[-1][1]['state'],'canceled')
        self.assertEqual(len(self.s.calls),2)

    def test_closed_stale_target_failure_terminalized_as_canceled(self):
        self.c.start(self.b); self.a.result='FAILURE'; self.s.target='d'*40; self.s.closed=True
        row=self.c.finish(self.b)
        self.assertEqual(row['plan']['state'],'canceled')
        self.assertEqual(self.s.calls[-1][1]['state'],'canceled')

    def test_stale_cancellation_recovers_uncertain_post_without_reposting(self):
        self.c.start(self.b); self.a.result='SUCCESS'; self.s.target='d'*40; self.s.fail='after'
        with self.assertRaises(Rejected): self.c.finish(self.b)
        self.assertEqual(self.rows()[-1]['phase'],'finish_intent')
        self.s.fail=None
        row=self.restart().recover(self.b)
        self.assertEqual((row['phase'],row['plan']['state']),('terminal','canceled'))
        self.assertEqual(len(self.s.calls),2)

    def test_source_change_with_target_change_still_blocks_cancellation(self):
        self.c.start(self.b); self.a.result='SUCCESS'; self.s.source='e'*40; self.s.target='d'*40
        with self.assertRaises(Rejected): self.c.finish(self.b)
        self.assertEqual(len(self.s.calls),1)

    def test_closed_mr_without_target_change_still_blocks_finish(self):
        self.c.start(self.b); self.a.result='SUCCESS'; self.s.closed=True
        with self.assertRaises(Rejected): self.c.finish(self.b)
        self.assertEqual(len(self.s.calls),1)

    def test_changed_proof_after_post(self):
        self.c.start(self.b); self.a.result='SUCCESS'; self.s.fail='after'
        with self.assertRaises(Rejected): self.c.finish(self.b)
        self.a.changed_proof=True
        with self.assertRaises(Rejected): self.restart().recover(self.b)
        self.assertEqual(len(self.s.calls),2)

    def test_wrong_controller_binding(self):
        self.a.bad_binding=True
        with self.assertRaises(Rejected): self.c.start(self.b)
        self.assertFalse(self.s.calls)

    def test_retry_explicit_fresh(self):
        old = self.complete('FAILURE','failure')
        b2 = replace(self.b,build_number=3)
        self.a.result=None
        with self.assertRaises(Rejected): self.c.start(b2)
        current=self.c.start(b2,retry=True)
        self.assertEqual(current['pipeline_id'],old['pipeline_id'])
        self.assertGreater(current['job_id'],old['job_id'])
        self.assertEqual(self.s.calls[-1][1]['pipeline_id'],'7')
        self.a.result='SUCCESS'; self.a.kind='success'
        self.assertEqual(self.restart().finish(b2)['plan']['state'],'success')
        self.assertEqual(len(self.rows()),2)
        with self.assertRaises(Rejected): self.c.recover(self.b)
        self.assertEqual(len(self.s.calls),4)

    def test_retry_build_replay(self):
        self.complete(); self.a.result=None
        for b in (self.b,replace(self.b,build_number=1)):
            with self.assertRaises(Rejected): self.c.start(b,retry=True)
        self.assertEqual(len(self.s.calls),2)

    def test_retry_pending(self):
        self.c.start(self.b)
        with self.assertRaises(Rejected): self.c.start(replace(self.b,build_number=3),retry=True)
        self.assertEqual(len(self.s.calls),1)

    def test_retry_landed_uncertain(self):
        self.complete(); self.a.result=None; self.s.fail='after'
        b=replace(self.b,build_number=3)
        with self.assertRaises(Rejected): self.c.start(b,retry=True)
        self.s.fail=None
        self.assertEqual(self.restart().recover(b)['phase'],'running')
        self.assertEqual(len(self.s.calls),3)

    def test_retry_prior_changed(self):
        self.complete(); self.a.result=None; self.s.jobs[0]['status']='failed'
        with self.assertRaises(Rejected): self.c.start(replace(self.b,build_number=3),retry=True)
        self.assertEqual(len(self.s.calls),2)

    def test_unknown_job(self):
        self.c.start(self.b); self.a.result='SUCCESS'
        self.s.jobs.append(self.s.jobs[-1] | {'id':9})
        with self.assertRaises(Rejected): self.c.finish(self.b)
        self.assertEqual(len(self.s.calls),1)

    def test_response_mismatch(self):
        self.s.fail='wrong-response'
        with self.assertRaises(Rejected): self.c.start(self.b)
        with self.assertRaises(Rejected): self.c.recover(self.b)
        self.assertEqual(len(self.s.calls),1)

    def test_cross_mr_lineage(self):
        self.c.start(self.b)
        b=replace(self.b,identity=replace(self.b.identity,iid=20))
        with self.assertRaises(Rejected): self.c.start(b)
        self.assertEqual(len(self.s.calls),1)

    def test_project_lock(self):
        with self.journal.locked(self.b):
            with self.assertRaises(BlockingIOError): self.c.start(self.b)
        self.assertFalse(self.s.calls)

    def test_journal_private_and_duplicate_json(self):
        self.c.start(self.b)
        with self.journal.locked(self.b) as path:
            path.chmod(0o644)
            with self.assertRaises(Rejected): self.journal.load(path,self.b)
            path.chmod(0o600); path.write_text('{"schema":1,"schema":1,"attempts":[]}')
            with self.assertRaises(Rejected): self.journal.load(path,self.b)

    def test_legacy_journal_not_adopted(self):
        self.c.start(self.b)
        with self.journal.locked(self.b) as path:
            data=json.loads(path.read_text()); data['schema']=1
            path.write_text(json.dumps(data))
            with self.assertRaises(Rejected): self.journal.load(path,self.b)
        self.assertEqual(len(self.s.calls),1)

    def test_journal_symlink(self):
        with self.journal.locked(self.b) as path: path.symlink_to(self.root/'missing')
        with self.assertRaises(Rejected): self.c.start(self.b)
        self.assertFalse(self.s.calls)

    def test_retry_new_target_fresh_eligibility(self):
        self.complete(); self.a.result=None
        b=replace(self.b,build_number=3,identity=replace(self.b.identity,target='d'*40))
        self.assertEqual(self.c.start(b,retry=True)['phase'],'running')
        self.a.result='SUCCESS'
        self.assertEqual(self.c.finish(b)['plan']['state'],'success')
        self.assertEqual(len(self.rows()),2)

    def test_unrelated_context(self):
        self.c.start(self.b); self.a.result='SUCCESS'
        self.s.jobs.append(self.s.jobs[-1] | {'id':9,'name':'other/context'})
        with self.assertRaises(Rejected): self.c.finish(self.b)
        self.assertEqual(len(self.s.calls),1)

    def test_publisher_changed(self):
        self.s.author=OWNER
        with self.assertRaises(Rejected): self.c.start(self.b)
        self.assertFalse(self.s.calls)

    def test_lost_start_response_then_build_finished(self):
        self.s.fail='after'
        with self.assertRaises(Rejected): self.c.start(self.b)
        self.s.fail=None; self.a.result='SUCCESS'
        self.assertEqual(self.restart().recover(self.b)['phase'],'running')
        self.assertEqual(self.c.finish(self.b)['plan']['state'],'success')
        self.assertEqual(len(self.s.calls),2)

    def test_no_retry_with_unjournaled_remote_attempt(self):
        from status_contract import fields
        self.s.post(self.b,fields(self.b,'running'),None)
        with self.assertRaises(Rejected): self.c.start(self.b)
        self.assertEqual(len(self.s.calls),1)

    def test_running_retry_transport(self):
        b=replace(self.b,build_number=3)
        fake=FakeOpener(dict(id=9,pipeline_id=7,sha=b.identity.source,ref=b.ref,name=CONTEXT,
                             status='running',target_url=b.url,allow_failure=False,author={'id':123}))
        from status_contract import fields
        self.assertEqual(StatusTransport('synthetic-token',fake).post(b,fields(b,'running',7))['id'],9)
        self.assertIn(b'pipeline_id=7',fake.calls[0][0].data)


if __name__ == '__main__': unittest.main(verbosity=2)
