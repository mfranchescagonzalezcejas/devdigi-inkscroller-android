#!/usr/bin/env python3
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import replace
from mr_contract import (Identity, Rejected, PROJECT, FILES, validate_metadata,
                         allowed_path, diff_paths, collect, read_at, strict_json)


class ContractTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.identity = Identity(PROJECT, 3, 42, 'a'*40, 'b'*40, 'c'*40)
        self.metadata = dict(project_id=PROJECT, source_project_id=PROJECT, target_project_id=PROJECT,
                             iid=3, state='opened', draft=False, work_in_progress=False,
                             author={'id':42}, target_branch='develop', source_branch='feat/3-fixture',
                             sha='a'*40, diff_refs={'head_sha':'a'*40,'base_sha':'b'*40,'start_sha':'b'*40})

    def test_metadata(self):
        self.assertEqual(validate_metadata(self.identity, self.metadata), 'feat/3-fixture')
        self.assertEqual(Identity.parse(self.identity.__dict__), self.identity)

    def test_metadata_rejects(self):
        for update in (dict(source_project_id=1), dict(target_project_id=1), dict(iid=4),
                       dict(state='closed'), dict(draft=True), dict(work_in_progress=True),
                       dict(author={'id':1}), dict(sha='d'*40), dict(target_branch='main'),
                       dict(source_branch='main'), dict(diff_refs={'head_sha':'a'*40,'base_sha':'d'*40,'start_sha':'b'*40})):
            with self.subTest(update=update), self.assertRaises(Rejected):
                validate_metadata(self.identity, self.metadata | update)

    def test_approval_shape(self):
        for update in (dict(project=1), dict(iid=True), dict(source='x'), dict(tree='0'*40), dict(extra=1)):
            with self.subTest(update=update), self.assertRaises(Rejected):
                Identity.parse(self.identity.__dict__ | update)

    def test_duplicate_json(self):
        p = self.root/'approval.json'; p.write_text('{"iid":1,"iid":2}')
        with self.assertRaises(Rejected): strict_json(p)

    def test_path_policy(self):
        for p in ('app/src/main/java/X.kt','app/src/test/java/Test.kt','docs/ci.md','odd/tasks/test.md'):
            self.assertTrue(allowed_path(p), p)
        for p in ('tools/validate','ci/jenkins/runner.sh','app/build.gradle.kts','app/src/main/../../build.gradle.kts',
                  'app/src/main/.gitattributes','app/src/main/a/build.gradle.kts','app/src/main/X.sh','docs//x.md'):
            self.assertFalse(allowed_path(p), p)

    def fixture_repo(self, path='app/src/main/java/X.kt', symlink=False, binary=False, content='changed\n'):
        repo=self.root/'repo'; repo.mkdir()
        def g(*args):
            env=os.environ | {'GIT_CONFIG_GLOBAL':'/dev/null','GIT_CONFIG_NOSYSTEM':'1',
                              'GIT_AUTHOR_NAME':'Fixture','GIT_COMMITTER_NAME':'Fixture',
                              'GIT_AUTHOR_EMAIL':'fixture@example.invalid','GIT_COMMITTER_EMAIL':'fixture@example.invalid'}
            return subprocess.check_output(['git','-C',str(repo),'-c','core.hooksPath=/dev/null',*args],env=env,stderr=subprocess.DEVNULL).decode().strip()
        g('init','-b','target'); (repo/'README.md').write_text('baseline\n'); g('add','.'); g('commit','-m','baseline')
        target=g('rev-parse','HEAD'); g('switch','-c','candidate')
        p=repo/path; p.parent.mkdir(parents=True,exist_ok=True)
        if symlink: p.symlink_to('/nonexistent')
        elif binary: p.write_bytes(b'\0\1binary')
        else: p.write_text(content)
        g('add','.'); g('commit','-m','candidate')
        return repo, replace(self.identity, source=g('rev-parse','HEAD'), target=target, tree=g('rev-parse','HEAD^{tree}'))

    def test_real_git_diff(self):
        repo, identity=self.fixture_repo()
        self.assertEqual(diff_paths(repo,identity),{'changed_paths':['app/src/main/java/X.kt'],'changed_lines':1})
        with self.assertRaises(Rejected): diff_paths(repo,replace(identity,tree='d'*40))

    def test_sensitive_diff(self):
        repo, identity=self.fixture_repo('tools/validate')
        with self.assertRaises(Rejected): diff_paths(repo,identity)

    def test_symlink_diff(self):
        repo, identity=self.fixture_repo(symlink=True)
        with self.assertRaises(Rejected): diff_paths(repo,identity)

    def test_binary_diff(self):
        repo, identity=self.fixture_repo(binary=True)
        with self.assertRaises(Rejected): diff_paths(repo,identity)

    def test_large_diff(self):
        repo, identity=self.fixture_repo(content='line\n'*1001)
        with self.assertRaises(Rejected): diff_paths(repo,identity)

    def artifacts(self):
        p=self.root/'scratch/evidence'; p.mkdir(parents=True)
        for name in FILES:
            f=p/name; f.parent.mkdir(exist_ok=True,parents=True); f.write_text('fixture\n')
        for name in ('app-dev-debug.apk','app-dev-debug-androidTest.apk'):
            with zipfile.ZipFile(p/'apk'/name,'w') as z: z.writestr('AndroidManifest.xml','synthetic')
        (p/'lint/lint-results-devDebug.xml').write_text('<issues/>')
        (p/'jvm-summary.txt').write_text(json.dumps(dict(tests=28,failures=0,errors=0,skipped=0))+'\n')
        (p/'junit').mkdir()
        root=ET.Element('testsuite',tests='28',failures='0',errors='0',skipped='0')
        for i in range(28): ET.SubElement(root,'testcase',classname='Fixture',name=f'test{i}')
        ET.ElementTree(root).write(p/'junit/TEST-fixture.xml')
        return p

    def test_collect(self):
        p=self.artifacts(); out=self.root/'out'
        self.assertEqual(collect(p,out)['jvm']['tests'],28)
        subprocess.run(['sha256sum','-c','--strict','SHA256SUMS'],cwd=out,check=True,stdout=subprocess.DEVNULL)

    def test_symlink_artifact(self):
        p=self.artifacts(); leaf=p/'gradle.txt'; leaf.unlink(); leaf.symlink_to('/etc/passwd')
        with self.assertRaises((OSError,Rejected)): collect(p,self.root/'out')

    def test_symlink_parent(self):
        p=self.artifacts(); (p/'junit').rename(p/'old'); (p/'junit').symlink_to(p/'old',target_is_directory=True)
        with self.assertRaises((OSError,Rejected)): collect(p,self.root/'out')

    def test_hardlink_artifact(self):
        p=self.artifacts(); os.link(p/'gradle.txt',self.root/'linked')
        with self.assertRaises(Rejected): collect(p,self.root/'out')

    def test_extra_file(self):
        p=self.artifacts(); (p/'extra').write_text('fixture')
        with self.assertRaises(Rejected): collect(p,self.root/'out')

    def test_artifact_size(self):
        p=self.artifacts(); fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY)
        try:
            with self.assertRaises(Rejected): read_at(fd,'gradle.txt',1)
        finally: os.close(fd)

    def test_bad_junit(self):
        p=self.artifacts(); (p/'junit/TEST-fixture.xml').write_text('<testsuite tests="28" failures="0" errors="0" skipped="0"/>')
        with self.assertRaises(Rejected): collect(p,self.root/'out')

    def test_bad_lint(self):
        p=self.artifacts(); (p/'lint/lint-results-devDebug.xml').write_text('<issues><issue severity="Fatal"/></issues>')
        with self.assertRaises(Rejected): collect(p,self.root/'out')

    def test_bad_apk(self):
        p=self.artifacts(); (p/'apk/app-dev-debug.apk').write_text('not a zip')
        with self.assertRaises(zipfile.BadZipFile): collect(p,self.root/'out')


if __name__ == '__main__': unittest.main(verbosity=2)
