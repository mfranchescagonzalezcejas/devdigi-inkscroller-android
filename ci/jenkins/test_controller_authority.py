import io
import json
from pathlib import Path
import tempfile
import unittest
import urllib.error
import xml.etree.ElementTree as ET

import test_mr_contract as fixtures
from controller_authority import ControllerAuthority, JenkinsReader, SUITES
from execution_evidence import (capture_failure, digest, replay_failure, verify_success,
                                TASKS, suite_counts)
from mr_contract import Identity, PROJECT, Rejected, collect
from status_contract import Binding, OWNER


def put(path, data):
    path.write_text(json.dumps(data)); path.chmod(0o600)


def suites(counts):
    return ''.join(f'Ran {n} tests in 0.001s\n\nOK\n' for n in counts)


class FakeReader:
    def __init__(self,b):
        self.data=dict(number=b.build_number,url=b.url,queueId=23,timestamp=123456,building=True,result=None)
    def build(self,b): return self.data.copy()


class ControllerTest(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.b=Binding(Identity(PROJECT,19,OWNER,'a'*40,'b'*40,'c'*40),'feat/19-fixture',2,123)
        self.read=FakeReader(self.b)
        self.run=self.root/'MR-19-2'; self.run.mkdir(mode=0o700)
        self.enroll=dict(binding=self.b.exact(),queue_id=23,timestamp=123456,deployment_sha256='e'*64)
        put(self.run/'enrollment.json',self.enroll)
        self.authority=ControllerAuthority(self.root,self.read,'e'*64)
        self.retained=self.run/'retained';self.retained.mkdir(mode=0o700)

    def terminal(self,result): self.read.data.update(building=False,result=result)

    def intake(self,kind,name,result):
        put(self.run/'intake.json',dict(enrollment=self.enroll,kind=kind,
            receipt_sha256=digest((self.retained/name).read_bytes()),manifest_sha256=result['manifest_sha256']))

    def success(self, counts=SUITES):
        p=fixtures.ContractTest.artifacts(self)
        (p/'gitleaks.txt').write_text('INF no leaks found\n')
        (p/'hook-tests.txt').write_text(suites((11,)))
        (p/'validator-tests.txt').write_text(suites(counts))
        (p/'gradle.txt').write_text(''.join(f'> Task :app:{t}\n' for t in TASKS)+'BUILD SUCCESSFUL in 2m\n')
        result=collect(p,self.retained/'artifacts')
        receipt=dict(identity=self.b.identity.__dict__,candidate={'identity':self.b.identity.__dict__},
                     artifacts=result,service_exit=0,service_cleanup='PASS',scratch_cleanup='PASS',cache_integrity='PASS',
                     result='DIAGNOSTIC_PASS',status_authorized=False,merge_authorized=False)
        put(self.retained/'receipt.json',receipt);self.intake('pass','receipt.json',result)
        self.terminal('SUCCESS')

    def failed_files(self, *, failure=True, log=True):
        p=self.retained/'scratch/project/app/build/test-results/testDevDebugUnitTest';p.mkdir(parents=True)
        (p/'binary').mkdir()
        root=ET.Element('testsuite',tests='28',failures=str(int(failure)),errors='0',skipped='0')
        for i in range(28):
            c=ET.SubElement(root,'testcase',classname='Fixture',name=f'test{i}')
            if i==0 and failure: ET.SubElement(c,'failure',message='synthetic assertion')
        ET.ElementTree(root).write(p/'TEST-fixture.xml')
        (self.retained/'service.log').write_text('> Task :app:testDevDebugUnitTest FAILED\nBUILD FAILED in 3m\n' if log else 'service timeout\n')
        return p

    def failure(self):
        self.failed_files()
        receipt=capture_failure(self.retained,self.b.identity,{'identity':self.b.identity.__dict__},1)
        self.intake('android_jvm','failure-receipt.json',receipt['artifacts']); self.terminal('FAILURE')

    def test_running_record(self): self.assertTrue(self.authority.record(self.b)['building'])
    def test_success(self):
        self.success(); self.assertEqual(self.authority.evidence(self.b)['kind'],'controller-verified-pass-v1')
    def test_success_replays_mr30_maintenance_suite_counts(self):
        historical='f'*64
        old_suites=(9,19,8,27,34,20,18,12,24,10,35)
        self.enroll['deployment_sha256']=historical
        put(self.run/'enrollment.json',self.enroll)
        self.authority=ControllerAuthority(
            self.root,self.read,'e'*64,accepted_deployments=(historical,),
            historical_suites={historical:old_suites})
        self.success(old_suites)
        self.assertEqual(self.authority.evidence(self.b)['kind'],'controller-verified-pass-v1')
        self.authority=ControllerAuthority(
            self.root,self.read,'e'*64,accepted_deployments=(historical,))
        with self.assertRaises(Rejected): self.authority.evidence(self.b)
    def test_failure(self):
        self.failure(); self.assertEqual(self.authority.evidence(self.b)['failure'],'android_jvm')
    def test_operational_failure(self):
        self.terminal('FAILURE'); self.assertIsNone(self.authority.evidence(self.b))
    def test_missing_success_intake(self):
        self.terminal('SUCCESS')
        with self.assertRaises(Rejected): self.authority.evidence(self.b)
    def test_running_not_evidence(self):
        with self.assertRaises(Rejected): self.authority.evidence(self.b)
    def test_wrong_queue(self):
        self.read.data['queueId']=24
        with self.assertRaises(Rejected): self.authority.record(self.b)
    def test_wrong_url_or_timestamp(self):
        for field in ('url','timestamp'):
            old=self.read.data[field];self.read.data[field]='wrong'
            with self.assertRaises(Rejected): self.authority.record(self.b)
            self.read.data[field]=old
    def test_wrong_enrollment(self):
        put(self.run/'enrollment.json',self.enroll|{'deployment_sha256':'f'*64})
        with self.assertRaises(Rejected): self.authority.record(self.b)
    def test_historical_enrollment_pin_is_read_without_rewriting(self):
        historical='f'*64
        put(self.run/'enrollment.json',self.enroll|{'deployment_sha256':historical})
        enrollment_path=self.run/'enrollment.json'; original=enrollment_path.read_bytes()
        authority=ControllerAuthority(self.root,self.read,'a'*64,accepted_deployments=(historical,))
        record=authority.record(self.b)
        self.assertTrue(record['building'])
        self.assertEqual(record['deployment_sha256'],historical)
        self.assertEqual(enrollment_path.read_bytes(),original)
    def test_receipt_tampering(self):
        self.success();(self.retained/'receipt.json').write_text('{}')
        with self.assertRaises(Rejected): self.authority.evidence(self.b)
    def test_manifest_tampering(self):
        self.success();(self.retained/'artifacts/gradle.txt').write_text('changed')
        with self.assertRaises(Rejected): self.authority.evidence(self.b)
    def test_wrong_suites(self):
        self.success((9,19,8))
        with self.assertRaises(Rejected): self.authority.evidence(self.b)
    def test_failure_without_junit_failure(self):
        self.failed_files(failure=False)
        with self.assertRaises(Rejected): capture_failure(self.retained,self.b.identity,{'identity':self.b.identity.__dict__},1)
        self.assertFalse((self.retained/'failure-receipt.json').exists())
    def test_failure_without_gradle_failure(self):
        self.failed_files(log=False)
        with self.assertRaises(Rejected): capture_failure(self.retained,self.b.identity,{'identity':self.b.identity.__dict__},1)
    def test_failure_symlink(self):
        p=self.failed_files();f=p/'TEST-fixture.xml';f.unlink();f.symlink_to('/nonexistent')
        with self.assertRaises(OSError): capture_failure(self.retained,self.b.identity,{'identity':self.b.identity.__dict__},1)
    def test_failure_manifest_changed(self):
        self.failure();(self.retained/'failure-artifacts/service.log').write_text('changed')
        with self.assertRaises(Rejected): self.authority.evidence(self.b)
    def test_reader_fixed_endpoint(self):
        b=self.b
        class Response(io.BytesIO): status=200
        class Opener:
            def open(inner,request,timeout):
                assert request.full_url==b.url+'api/json?tree=number,url,queueId,timestamp,building,result'
                assert request.get_method()=='GET' and timeout==15
                assert request.get_header('Authorization').startswith('Basic ')
                return Response(b'{"number":2}')
        self.assertEqual(JenkinsReader('fixture','synthetic',Opener()).build(b),{'number':2})
    def test_reader_unavailable(self):
        class Opener:
            def open(inner,request,timeout): raise urllib.error.URLError('synthetic')
        with self.assertRaises(Rejected): JenkinsReader('fixture','synthetic',Opener()).build(self.b)


if __name__=='__main__': unittest.main(verbosity=2)
