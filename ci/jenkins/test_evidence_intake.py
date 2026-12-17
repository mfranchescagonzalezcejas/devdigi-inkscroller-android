import io
import json
from pathlib import Path
import stat
import tempfile
import unittest
import zipfile
import warnings
from dataclasses import replace
from unittest.mock import patch

from controller_authority import ControllerAuthority, SUITES
from evidence_intake import enroll, export_evidence, intake, tag, unpack
from mr_contract import Identity, PROJECT, Rejected
from status_contract import Binding, OWNER
import test_controller_authority as fixtures
from test_controller_authority import FakeReader


class IntakeTest(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.root=Path(t.name)
        self.b=Binding(Identity(PROJECT,19,OWNER,'a'*40,'b'*40,'c'*40),'feat/19-fixture',90,2,123)
        self.read=FakeReader(self.b)
        self.control=self.root/'controller'; self.control.mkdir(mode=0o700)
        self.pin='e'*64; self.key=b'k'*32
        self.authority=ControllerAuthority(self.control,self.read,self.pin)
        self.enroll=enroll(self.control,self.b,self.read,self.pin)
        self.run=self.control/'MR-19-2'
        self.source=self.root/'agent'; self.source.mkdir(mode=0o700)

    def source_fixture(self, kind):
        # Reuse the existing test fixture implementation without running its test cases.
        f=fixtures.ControllerTest(); f.setUp(); self.addCleanup(f.doCleanups)
        if kind=='pass': f.success()
        else: f.failure()
        return f.retained

    def package(self,kind='pass'):
        return export_evidence(self.source_fixture(kind),self.b,self.enroll,kind,self.key)

    def accept(self,kind,payload,mac):
        return intake(self.authority,self.b,self.enroll,kind,self.key,payload,mac)

    def test_success_and_completed_readback(self):
        p,m=self.package(); self.accept('pass',p,m)
        self.read.data.update(building=False,result='SUCCESS')
        self.assertEqual(self.authority.evidence(self.b)['kind'],'controller-verified-pass-v1')

    def test_jvm_failure(self):
        p,m=self.package('android_jvm'); self.accept('android_jvm',p,m)
        self.read.data.update(building=False,result='FAILURE')
        self.assertEqual(self.authority.evidence(self.b)['failure'],'android_jvm')

    def test_duplicate_enrollment(self):
        with self.assertRaises(FileExistsError): enroll(self.control,self.b,self.read,self.pin)

    def test_wrong_enrollment_build(self):
        b=replace(self.b,build_number=3)
        with self.assertRaises(Rejected): enroll(self.control,b,self.read,self.pin)
        self.assertFalse((self.control/'MR-19-3').exists())

    def test_completed_enrollment(self):
        self.read.data.update(building=False,result='SUCCESS')
        with self.assertRaises(Rejected): enroll(self.control,self.b,self.read,self.pin)

    def test_bad_key(self):
        p,m=self.package()
        with self.assertRaises(Rejected): intake(self.authority,self.b,self.enroll,'pass',b'z'*32,p,m)
        self.assertFalse((self.run/'intake-claimed').exists())

    def test_tampering(self):
        p,m=self.package()
        with self.assertRaises(Rejected): self.accept('pass',p+b'changed',m)

    def test_wrong_kind(self):
        p,m=self.package()
        with self.assertRaises(Rejected): self.accept('android_jvm',p,m)

    def test_wrong_attempt(self):
        p,m=self.package(); altered=self.enroll|{'queue_id':24}
        with self.assertRaises(Rejected): intake(self.authority,self.b,altered,'pass',self.key,p,m)

    def test_replay(self):
        p,m=self.package(); self.accept('pass',p,m)
        with self.assertRaises(Rejected): self.accept('pass',p,m)

    def test_interrupted_claim(self):
        p,m=self.package(); (self.run/'intake-claimed').mkdir()
        with self.assertRaises(FileExistsError): self.accept('pass',p,m)
        self.assertFalse((self.run/'intake.json').exists())

    def test_completed_outcome_mismatch(self):
        p,m=self.package(); self.read.data.update(building=False,result='FAILURE')
        with self.assertRaises(Rejected): self.accept('pass',p,m)

    def archive(self,name,*,compression=zipfile.ZIP_STORED,symlink=False):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w',compression=compression) as z:
            info=zipfile.ZipInfo(name); info.compress_type=compression
            if symlink: info.external_attr=(stat.S_IFLNK|0o777)<<16
            z.writestr(info,b'fixture')
        return buf.getvalue()

    def test_path_escape(self):
        p=self.archive('../receipt.json'); m=tag(self.key,self.enroll,'pass',p)
        with self.assertRaises(Rejected): self.accept('pass',p,m)
        self.assertFalse((self.run/'retained').exists())
        self.assertFalse((self.run/'intake.json').exists())

    def test_archive_symlink(self):
        p=self.archive('receipt.json',symlink=True)
        with self.assertRaises(Rejected): unpack(p,'pass',self.source)

    def test_compressed_archive(self):
        p=self.archive('receipt.json',compression=zipfile.ZIP_DEFLATED)
        with self.assertRaises(Rejected): unpack(p,'pass',self.source)

    def test_cross_attempt_mac(self):
        p,m=self.package(); other=replace(self.b,build_number=3,note_id=91)
        self.read.data.update(number=3,url=other.url,queueId=24,timestamp=123457)
        new=enroll(self.control,other,self.read,self.pin)
        with self.assertRaises(Rejected): intake(self.authority,other,new,'pass',self.key,p,m)
        self.assertFalse((self.control/'MR-19-3/intake-claimed').exists())

    def test_duplicate_archive_entry(self):
        buf=io.BytesIO()
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',UserWarning)
            with zipfile.ZipFile(buf,'w') as archive:
                archive.writestr('receipt.json',b'one')
                archive.writestr('receipt.json',b'two')
        with self.assertRaises(Rejected): unpack(buf.getvalue(),'pass',self.source)

    def test_size_bound(self):
        with patch('evidence_intake.MAX_ENVELOPE',1), self.assertRaises(Rejected):
            tag(self.key,self.enroll,'pass',b'xx')


if __name__=='__main__': unittest.main(verbosity=2)
