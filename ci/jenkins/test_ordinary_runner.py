#!/usr/bin/env python3
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contextlib import ExitStack
from ordinary_runner import digest, verify_cache, lock_all, run_bounded, Rejected


class RunnerTest(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup); self.root=Path(temp.name)

    def cache(self):
        cache=self.root/'cache'; cache.mkdir(); (cache/'modules-2').mkdir()
        (cache/'identity.txt').write_text('fixture\n'); (cache/'modules-2/file').write_text('fixture\n')
        m=cache/'SHA256SUMS'
        m.write_text(''.join(f'{digest(cache/n)}  {n}\n' for n in ('identity.txt','modules-2/file')))
        return cache,digest(m)

    def test_cache_ok(self):
        cache,pin=self.cache(); verify_cache(cache,pin)

    def test_cache_changed(self):
        cache,pin=self.cache(); (cache/'modules-2/file').write_text('changed')
        with self.assertRaises(Rejected): verify_cache(cache,pin)

    def test_cache_added(self):
        cache,pin=self.cache(); (cache/'modules-2/new').write_text('new')
        with self.assertRaises(Rejected): verify_cache(cache,pin)

    def test_manifest_changed(self):
        cache,pin=self.cache(); (cache/'SHA256SUMS').write_text('changed')
        with self.assertRaises(Rejected): verify_cache(cache,pin)

    def test_shared_lock(self):
        p=self.root/'lock'; p.touch()
        with ExitStack() as stack:
            lock_all(stack,[p])
            with ExitStack() as other, self.assertRaises(BlockingIOError): lock_all(other,[p])
        with ExitStack() as stack: lock_all(stack,[p])

    def test_output_limit(self):
        with self.assertRaises(Rejected):
            run_bounded([sys.executable,'-c','print("x"*10000)'],self.root/'log',timeout=5,limit=64)

    def test_timeout(self):
        with self.assertRaises(subprocess.TimeoutExpired):
            run_bounded([sys.executable,'-c','import time; time.sleep(10)'],self.root/'log',timeout=.15)

    def test_exit_and_log(self):
        p=self.root/'log'; self.assertEqual(run_bounded([sys.executable,'-c','print("fixture"); raise SystemExit(7)'],p,timeout=5),7)
        self.assertEqual(p.read_text(),'fixture\n')


if __name__=='__main__': unittest.main(verbosity=2)
