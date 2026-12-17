import base64
import unittest
from unittest.mock import patch

import test_evidence_intake as fixtures
from evidence_transport import CHUNK, validate_plan, stage_payload, stage_evidence, receive_evidence
from evidence_intake import durable_file
from mr_contract import Rejected
from status_coordinator import encoded


class TransportTest(unittest.TestCase):
    def setUp(self):
        self.f = fixtures.IntakeTest()
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.root = self.f.root

    def stage(self, data=b'abc'):
        return stage_payload(self.root/'stage', data, 'a'*64)

    def assemble(self, kind):
        f = self.f
        stage = self.root/'stage'
        plan = stage_evidence(stage, f.source_fixture(kind), f.b, f.enroll, kind, f.key)
        incoming = self.root/'incoming'; incoming.mkdir(mode=0o700)
        payload = b''.join(base64.b64decode((stage/f'chunk-{i:04d}.b64').read_bytes(), validate=True)
                           for i in range(len(plan['chunks'])))
        durable_file(incoming/'envelope.zip', payload)
        durable_file(incoming/'plan.json', encoded(plan))
        return incoming, plan

    def accept(self, kind, root, key=None):
        f = self.f
        return receive_evidence(f.authority, f.b, f.enroll, kind, f.key if key is None else key, root)

    def test_partial_last_chunk(self):
        p = self.stage(b'x'*(CHUNK+257))
        self.assertEqual([r[0] for r in p['chunks']], [CHUNK,257])

    def test_maximum_plan(self):
        p = dict(version=1,total=200*CHUNK,sha256='a'*64,mac='b'*64,chunks=[[CHUNK,'c'*64] for _ in range(200)])
        self.assertEqual(validate_plan(p), p)

    def test_invalid_size(self):
        for total in (0, 200*CHUNK+1, True):
            with self.subTest(total=total), self.assertRaises(Rejected):
                validate_plan(dict(version=1,total=total,sha256='a'*64,mac='b'*64,chunks=[]))

    def test_invalid_count_and_shape(self):
        p = self.stage()
        for rows in ([], [[2,'a'*64]], [[3,'bad']], [[3,'a'*64],[1,'a'*64]]):
            with self.subTest(rows=rows), self.assertRaises(Rejected): validate_plan(p|{'chunks':rows})

    def test_no_overwrite(self):
        self.stage()
        with self.assertRaises(FileExistsError): self.stage()

    def test_plan_published_last(self):
        with patch('evidence_transport.durable_file', side_effect=OSError('synthetic interruption')):
            with self.assertRaises(OSError): self.stage()
        self.assertFalse((self.root/'stage/plan.json').exists())

    def test_positive(self):
        root,_ = self.assemble('pass'); self.accept('pass',root)
        self.f.read.data.update(building=False,result='SUCCESS')
        self.assertTrue(self.f.authority.evidence(self.f.b)['complete'])

    def test_negative(self):
        root,_ = self.assemble('android_jvm'); self.accept('android_jvm',root)
        self.f.read.data.update(building=False,result='FAILURE')
        self.assertEqual(self.f.authority.evidence(self.f.b)['failure'],'android_jvm')

    def test_wrong_key_and_replay(self):
        root,_ = self.assemble('pass')
        with self.assertRaises(Rejected): self.accept('pass',root,b'z'*32)
        self.assertFalse((self.f.run/'intake-claimed').exists())
        self.accept('pass',root)
        with self.assertRaises(Rejected): self.accept('pass',root)

    def test_tampered_payload(self):
        root,_ = self.assemble('pass'); p=root/'envelope.zip'
        data=p.read_bytes(); p.write_bytes(bytes([data[0]^1])+data[1:])
        with self.assertRaises(Rejected): self.accept('pass',root)
        self.assertFalse((self.f.run/'intake-claimed').exists())

    def test_tampered_chunk_plan(self):
        root,plan = self.assemble('pass'); plan['chunks'][0][1]='a'*64
        (root/'plan.json').write_bytes(encoded(plan))
        with self.assertRaises(Rejected): self.accept('pass',root)

    def test_bad_inventory_or_symlink(self):
        root,_ = self.assemble('pass'); extra=root/'extra'; extra.touch()
        with self.assertRaises(Rejected): self.accept('pass',root)
        extra.unlink(); p=root/'envelope.zip'; p.unlink(); p.symlink_to('/nonexistent')
        with self.assertRaises(Rejected): self.accept('pass',root)


if __name__ == '__main__': unittest.main(verbosity=2)
