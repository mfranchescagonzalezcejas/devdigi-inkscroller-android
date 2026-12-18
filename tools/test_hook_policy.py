#!/usr/bin/env python3
import os
from pathlib import Path
import tempfile
import unittest
from hook_policy import CONVENTIONAL, REQUIRED, digest, push_refs, reusable, outgoing_range


class HookPolicyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = Path(self.tmp.name)
        for name in REQUIRED | {'jvm-reports/TEST-fixture.xml'}:
            p = self.run_dir / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text('fixture\n')
        self.result = self.run_dir / 'result.txt'
        self.result.write_text('SOURCE_TREE=tree\nBASE=base\nMODE=offline\nSTAGE=complete\nEXIT_CODE=0\nQUALITY_GATE=PASS\nDEVICE_TESTS=NOT_EXECUTED\nLIVE_API_TESTS=NOT_EXECUTED\nRELEASE=NOT_EXECUTED\n')
        for phase in ('before', 'after'):
            (self.run_dir / f'context-{phase}.txt').write_text('context\n')
        self.seal()

    def seal(self):
        lines = [f'{digest(p)}  ./{p.relative_to(self.run_dir)}\n' for p in sorted(self.run_dir.rglob('*')) if p.is_file() and p.name != 'SHA256SUMS']
        (self.run_dir / 'SHA256SUMS').write_text(''.join(lines))

    def eligible(self, tree='tree', base='base', ctx='context', now=None):
        return reusable(self.run_dir, tree, base, ctx, now)

    def test_exact(self):
        self.assertTrue(self.eligible())

    def test_changed_tree(self):
        self.assertFalse(self.eligible(tree='different'))

    def test_changed_base(self):
        self.assertFalse(self.eligible(base='different'))

    def test_changed_context(self):
        self.assertFalse(self.eligible(ctx='different'))

    def test_changed_during_run(self):
        (self.run_dir / 'context-after.txt').write_text('different\n')
        self.seal()
        self.assertFalse(self.eligible())

    def test_expired(self):
        self.assertFalse(self.eligible(now=self.result.stat().st_mtime + 901))

    def test_tampering(self):
        (self.run_dir / 'gradle.txt').write_text('changed')
        self.assertFalse(self.eligible())

    def test_missing_manifest_entry(self):
        (self.run_dir / 'gradle.txt').unlink()
        self.seal()
        self.assertFalse(self.eligible())

    def test_failed(self):
        self.result.write_text(self.result.read_text().replace('QUALITY_GATE=PASS', 'QUALITY_GATE=FAIL'))
        self.seal()
        self.assertFalse(self.eligible())

    def test_ref(self):
        head = 'a' * 40
        line = f'refs/heads/feat/x {head} refs/heads/feat/x {"0"*40}'
        self.assertTrue(push_refs([line], head))
        self.assertFalse(push_refs([], head))
        self.assertEqual(outgoing_range('0'*40,head,'c'*40),'c'*40+'..'+head)
        self.assertEqual(outgoing_range('b'*40,head,'c'*40),'b'*40+'..'+head)
        with self.assertRaises(ValueError): outgoing_range('--all',head,'c'*40)
        for rows, oid in [([line], 'b'*40), ([line, line], head), ([line.replace('feat/x', 'main')], head), ([line.replace('refs/heads/feat/x', 'refs/tags/v1')], head)]:
            with self.assertRaises(ValueError):
                push_refs(rows, oid)

    def test_messages(self):
        for msg in ('feat(auth): add login', 'fix!: change contract', 'Revert "feat: old"'):
            self.assertIsNotNone(CONVENTIONAL.fullmatch(msg))
        for msg in ('random update', 'feat: ', 'fix(Auth): text'):
            self.assertIsNone(CONVENTIONAL.fullmatch(msg))


if __name__ == '__main__':
    unittest.main(verbosity=2)
