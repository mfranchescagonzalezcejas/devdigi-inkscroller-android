import io
import json
import unittest
import urllib.error
import urllib.parse
from dataclasses import replace

from mr_contract import Identity, Rejected, PROJECT
from status_contract import (OWNER, CONTEXT, GATES, Binding, authorize, begin, active,
                             terminal, StatusTransport, StatusReader, fields)


class FakeResponse(io.BytesIO):
    status = 201


class FakeOpener:
    def __init__(self, data=None, fail=False):
        self.data, self.fail, self.calls = data, fail, []

    def open(self, request, timeout):
        self.calls.append((request, timeout))
        if self.fail:
            raise urllib.error.URLError('synthetic')
        return FakeResponse(json.dumps(self.data).encode())


class StatusTest(unittest.TestCase):
    def setUp(self):
        self.i = Identity(PROJECT, 19, OWNER, 'a'*40, 'b'*40, 'c'*40)
        self.b = Binding(self.i, 'feat/19-fixture', 2, 123)
        self.mr = dict(project_id=PROJECT, source_project_id=PROJECT, target_project_id=PROJECT,
                       iid=19, state='opened', draft=False, author={'id': OWNER}, target_branch='develop',
                       source_branch=self.b.ref, sha=self.i.source,
                       diff_refs=dict(head_sha=self.i.source, base_sha=self.i.target, start_sha=self.i.target))
        self.running = dict(binding=self.b.exact(), building=True, result=None)
        self.finished = dict(binding=self.b.exact(), building=False, result='SUCCESS')
        self.success = dict(binding=self.b.exact(), kind='controller-verified-pass-v1', complete=True,
                            gates=dict.fromkeys(GATES, True), manifest_sha256='e'*64)
        self.job = dict(id=8, pipeline_id=7, sha=self.i.source, ref=self.b.ref, name=CONTEXT,
                        target_url=self.b.url, status='running', author={'id':123}, allow_failure=False)
        self.pipe = dict(id=7, project_id=PROJECT, sha=self.i.source, ref=self.b.ref, source='external', status='running')

    def auth(self, **kw):
        return authorize(self.b, **(dict(mr=self.mr, source_tip=self.i.source, target_tip=self.i.target,
                  user={'id':123}) | kw))

    def final(self, **kw):
        return terminal(self.b, **(dict(record=self.finished, evidence=self.success, statuses=[self.job],
                  pipelines=[self.pipe], job_id=8, pipeline_id=7) | kw))

    def test_no_merge_approval_required(self):
        self.auth()
        for approved in (False, True):
            self.auth(mr=self.mr | {'approved':approved})

    def test_head_pipeline(self):
        self.auth(mr=self.mr | {'head_pipeline':self.pipe}, pipeline_id=7)
        with self.assertRaises(Rejected): self.auth(mr=self.mr | {'head_pipeline':self.pipe}, pipeline_id=9)
        with self.assertRaises(Rejected): self.auth(pipeline_id=7)

    def test_stale_target(self):
        with self.assertRaises(Rejected): self.auth(target_tip='d'*40)

    def test_stale_source(self):
        with self.assertRaises(Rejected): self.auth(source_tip='d'*40)

    def test_wrong_project_draft(self):
        for change in (dict(source_project_id=2), dict(draft=True), dict(state='closed')):
            with self.assertRaises(Rejected): self.auth(mr=self.mr | change)

    def test_ineligible_mr(self):
        for change in (dict(author={'id':123}), dict(iid=20), dict(target_branch='main'), dict(source_branch='feat/other')):
            with self.assertRaises(Rejected): self.auth(mr=self.mr | change)

    def test_separate_publisher(self):
        with self.assertRaises(Rejected): replace(self.b, publisher_id=OWNER)
        with self.assertRaises(Rejected): self.auth(user={'id':OWNER})

    def test_begin(self):
        self.assertEqual(begin(self.b,self.running,[],[])['state'],'running')

    def test_begin_replay(self):
        with self.assertRaises(Rejected): begin(self.b,self.running,[self.job],[self.pipe])

    def test_success(self):
        self.assertEqual(self.final()['state'],'success')
        self.assertEqual(self.final()['pipeline_id'],'7')

    def test_running_not_final(self):
        with self.assertRaises(Rejected): self.final(record=self.running)

    def test_wrong_controller_binding(self):
        with self.assertRaises(Rejected): self.final(record=self.finished | {'binding':replace(self.b,build_number=3).exact()})

    def test_incomplete_evidence(self):
        for e in ({'result':'DIAGNOSTIC_PASS'}, self.success | {'gates':{}}, self.success | {'complete':False},
                  self.success | {'manifest_sha256':'invalid'}):
            with self.assertRaises(Rejected): self.final(evidence=e)

    def test_candidate_failure(self):
        e=dict(binding=self.b.exact(),kind='controller-verified-candidate-failure-v1',failure='android_jvm',
               service_cleanup=True,cache_integrity=True)
        self.assertEqual(self.final(record=self.finished | {'result':'FAILURE'}, evidence=e)['state'],'failed')

    def test_operational_failure(self):
        self.assertEqual(self.final(record=self.finished | {'result':'FAILURE'},evidence=None)['state'],'canceled')
        self.assertEqual(self.final(record=self.finished | {'result':'ABORTED'},evidence=self.success)['state'],'canceled')

    def test_competing_pipeline(self):
        with self.assertRaises(Rejected): self.final(pipelines=[self.pipe,self.pipe | {'id':9}])

    def test_untrusted_pipeline(self):
        with self.assertRaises(Rejected): self.final(pipelines=[self.pipe | {'source':'push'}])

    def test_wrong_status_author(self):
        with self.assertRaises(Rejected): self.final(statuses=[self.job | {'author':{'id':OWNER}}])

    def test_newer_attempt_and_terminal_replay(self):
        for jobs in ([self.job,self.job | {'id':9}], [self.job | {'status':'success'}]):
            with self.assertRaises(Rejected): self.final(statuses=jobs)

    def test_terminal_readback(self):
        self.assertEqual(active(self.b,[self.job | {'status':'success'}],[self.pipe | {'status':'success'}],8,7,state='success')['id'],8)

    def test_post_identity(self):
        fake=FakeOpener(self.job | {'status':'success'})
        reply=StatusTransport('synthetic-token',fake).post(self.b,self.final(),8)
        self.assertEqual(reply['id'],8)
        req,t=fake.calls[0]
        self.assertEqual(req.full_url,f'https://gitlab.com/api/v4/projects/{PROJECT}/statuses/{self.i.source}')
        self.assertEqual(t,15)
        self.assertIn(b'pipeline_id=7',req.data)

    def test_post_no_retry(self):
        fake=FakeOpener(fail=True)
        with self.assertRaises(Rejected): StatusTransport('synthetic-token',fake).post(self.b,self.final(),8)
        self.assertEqual(len(fake.calls),1)

    def test_post_bad_response_or_plan(self):
        fake=FakeOpener(self.job | {'id':10,'status':'success'})
        transport=StatusTransport('synthetic-token',fake)
        with self.assertRaises(Rejected): transport.post(self.b,self.final(),8)
        with self.assertRaises(Rejected): transport.post(self.b,self.final() | {'ref':'main'},8)
        self.assertEqual(len(fake.calls),1)


    def test_reader_snapshot_does_not_read_approval_notes(self):
        outer = self
        paths = []
        class Opener:
            def open(inner, request, timeout):
                path = urllib.parse.unquote(urllib.parse.urlsplit(request.full_url).path)
                paths.append(path)
                if path.endswith('/merge_requests/19'):
                    data = outer.mr
                elif path.endswith('/repository/branches/'+outer.b.ref):
                    data = dict(name=outer.b.ref,commit={'id':outer.i.source})
                elif path.endswith('/repository/branches/develop'):
                    data = dict(name='develop',commit={'id':outer.i.target})
                else: raise AssertionError(path)
                response=FakeResponse(json.dumps(data).encode()); response.status=200
                return response
        snapshot=StatusReader(opener=Opener()).snapshot(self.b)
        self.assertEqual(snapshot,dict(mr=self.mr,source_tip=self.i.source,target_tip=self.i.target))
        self.assertEqual(len(paths),3)

    def test_reader_inventory(self):
        outer = self
        class Opener:
            def open(inner, request, timeout):
                parsed = urllib.parse.urlsplit(request.full_url)
                q = urllib.parse.parse_qs(parsed.query)
                if parsed.path.endswith('/statuses'):
                    data = [{k:v for k,v in outer.job.items() if k != 'pipeline_id'}]
                elif parsed.path.endswith('/pipelines/7'):
                    data = outer.pipe
                elif parsed.path.endswith('/pipelines'):
                    data = [{'id':7}]
                else: raise AssertionError(parsed.path)
                response = FakeResponse(json.dumps(data).encode()); response.status = 200
                return response
        reader=StatusReader(opener=Opener())
        jobs,pipes=reader.status_inventory(self.b)
        self.assertEqual(jobs,[self.job]); self.assertEqual(pipes,[self.pipe])


    def test_reader_inconsistent(self):
        outer=self
        class Opener:
            def open(inner, request, timeout):
                parsed=urllib.parse.urlsplit(request.full_url)
                if parsed.path.endswith('/statuses'):
                    data=[] if 'pipeline_id=' in parsed.query else [outer.job]
                elif parsed.path.endswith('/pipelines/7'): data=outer.pipe
                elif parsed.path.endswith('/pipelines'): data=[{'id':7}]
                else: raise AssertionError(parsed.path)
                response=FakeResponse(json.dumps(data).encode()); response.status=200
                return response
        with self.assertRaises(Rejected): StatusReader(opener=Opener()).status_inventory(self.b)


    def test_reader_repeated_page(self):
        class Opener:
            def open(inner, request, timeout):
                response=FakeResponse(json.dumps([{'id':i} for i in range(1,101)]).encode()); response.status=200
                return response
        with self.assertRaises(Rejected): StatusReader(opener=Opener())._pages('/projects/90401187/pipelines')

if __name__ == '__main__': unittest.main(verbosity=2)
