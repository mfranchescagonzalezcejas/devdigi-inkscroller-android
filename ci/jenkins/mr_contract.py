#!/usr/bin/env python3
"""Trusted ordinary CI preparation/collection for explicitly reviewed InkScroller MRs.
No merge, status write, credential binding or candidate code execution here.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass

PROJECT = 90401187
REPO = 'https://gitlab.com/devdigi-projects/public/inkscroller/devdigi-inkscroller-android.git'
SHA = re.compile(r'[0-9a-f]{40}\Z')
BRANCH = re.compile(r'(?:feat|fix|docs|test|refactor|chore|ci)/[A-Za-z0-9][A-Za-z0-9._/-]*\Z')
PATH = re.compile(r'[A-Za-z0-9_./-]+\Z')
TEST = re.compile(r'TEST-[A-Za-z0-9_.$-]+\.xml\Z')
MIB = 1024**2
MAX_CHANGED_LINES = 1000
MAX_BUNDLE = 32 * MIB
MAX_ARTIFACTS = 192 * MIB
FILES = {
    'gitleaks.txt': 2*MIB, 'hook-tests.txt': 2*MIB,
    'validator-tests.txt': 2*MIB, 'gradle.txt': 8*MIB,
    'jvm-summary.txt': 64*1024,
    'apk/app-dev-debug.apk': 64*MIB,
    'apk/app-dev-debug-androidTest.apk': 64*MIB,
    'lint/lint-results-devDebug.xml': 4*MIB,
    'lint/lint-results-devDebug.html': 8*MIB,
}

class Rejected(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Rejected(message)


def strict_json(path):
    def pairs(items):
        result = {}
        for k, v in items:
            require(k not in result, 'duplicate JSON key')
            result[k] = v
        return result
    p = Path(path)
    require(p.is_file() and not p.is_symlink() and p.stat().st_size <= MIB,
            'invalid metadata/approval file')
    return json.loads(p.read_bytes(), object_pairs_hook=pairs)


@dataclass(frozen=True)
class Identity:
    project: int
    iid: int
    owner: int
    source: str
    target: str
    tree: str

    @classmethod
    def parse(cls, value):
        require(isinstance(value, dict) and set(value) == set(cls.__annotations__), 'approval schema')
        obj = cls(**value)
        require(type(obj.project) is int and obj.project == PROJECT, 'wrong project')
        require(all(type(i) is int and i > 0 for i in (obj.iid, obj.owner)), 'invalid IID/owner')
        require(all(isinstance(x, str) and SHA.fullmatch(x) and x != '0'*40
                    for x in (obj.source, obj.target, obj.tree)), 'invalid object identity')
        require(obj.source != obj.target, 'empty candidate')
        return obj


def validate_metadata(identity, mr):
    """Caller must authenticate owner approval and retrieve fresh GitLab metadata."""
    require(isinstance(mr, dict), 'invalid MR')
    require(all(type(mr.get(k)) is int and mr[k] == PROJECT
                for k in ('project_id', 'source_project_id', 'target_project_id')), 'wrong project/fork')
    require(type(mr.get('iid')) is int and mr['iid'] == identity.iid, 'wrong MR')
    require(mr.get('state') == 'opened' and mr.get('draft') is False
            and mr.get('work_in_progress') is not True, 'not an opened non-draft MR')
    require(isinstance(mr.get('author'), dict) and mr['author'].get('id') == identity.owner, 'not owner-authored')
    require(mr.get('target_branch') == 'develop', 'target must be develop')
    branch = mr.get('source_branch')
    require(isinstance(branch, str) and BRANCH.fullmatch(branch), 'unsupported branch')
    require(mr.get('sha') == identity.source, 'source changed')
    refs = mr.get('diff_refs')
    require(isinstance(refs, dict) and refs.get('head_sha') == identity.source
            and refs.get('base_sha') == identity.target and refs.get('start_sha') == identity.target,
            'diff identity changed or unsupported topology')
    return branch


def git(repo, *args):
    env = {'PATH': '/usr/bin:/bin', 'HOME': '/nonexistent', 'LC_ALL': 'C',
           'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null',
           'GIT_TERMINAL_PROMPT': '0', 'GIT_NO_REPLACE_OBJECTS': '1'}
    cmd = ['git', '-c', 'core.hooksPath=/dev/null', '-c', 'protocol.file.allow=never',
           '-c', 'http.followRedirects=false', '-C', str(repo), *args]
    return subprocess.check_output(cmd, env=env, stdin=subprocess.DEVNULL, timeout=120)


def allowed_path(path):
    parts = path.split('/')
    if not PATH.fullmatch(path) or any(not p or p.startswith('.') for p in parts):
        return False
    if any(p in ('build.gradle', 'settings.gradle', 'build.gradle.kts', 'settings.gradle.kts',
                 'gradle.properties', 'Jenkinsfile', 'gradlew', 'gradlew.bat') for p in parts):
        return False
    return ((path.startswith(('docs/', 'odd/tasks/')) and path.endswith('.md')) or
            (len(parts) >= 4 and parts[:2] == ['app', 'src'] and
             parts[2] in ('main', 'test', 'androidTest', 'dev', 'staging', 'pro', 'debug') and
             path.endswith(('.kt', '.java', '.xml', '.json', '.txt', '.md', '.properties'))))


def diff_paths(repo, identity):
    require(git(repo, 'rev-parse', 'refs/heads/candidate').decode().strip() == identity.source,
            'fetched source differs')
    require(git(repo, 'rev-parse', 'refs/heads/target').decode().strip() == identity.target,
            'fetched target differs')
    require(git(repo, 'rev-parse', identity.source+'^{tree}').decode().strip() == identity.tree, 'tree differs')
    require(git(repo, 'merge-base', identity.source, identity.target).decode().strip() == identity.target,
            'target is not source ancestor')
    # Reject links/submodules even if introduced under an otherwise allowed name.
    for record in git(repo, 'ls-tree', '-r', '-z', identity.source).split(b'\0'):
        if record:
            mode = record.split(b' ', 1)[0]
            require(mode in (b'100644', b'100755'), 'unsupported candidate tree mode')
    common = ['--no-ext-diff', '--no-textconv', '--no-renames', '--ignore-submodules=none']
    raw = git(repo, 'diff', '--raw', '--no-abbrev', '-z', *common, identity.target, identity.source).split(b'\0')
    require(raw[-1] == b'' and len(raw[:-1]) % 2 == 0, 'malformed raw diff')
    changed = []
    for header, name in zip(raw[:-1:2], raw[1:-1:2]):
        fields = header.split()
        require(len(fields) == 5 and fields[0] in (b':000000', b':100644')
                and fields[1] in (b'000000', b'100644') and fields[4] in (b'A', b'M', b'D'), 'unsupported change mode')
        path = name.decode('utf-8', 'strict')
        require(allowed_path(path), 'path requires separate review: '+path)
        changed.append(path)
    require(changed and len(changed) == len(set(changed)), 'empty/duplicate changes')
    stats = git(repo, 'diff', '--numstat', '-z', *common, identity.target, identity.source).split(b'\0')
    total, paths = 0, []
    for entry in stats:
        if entry:
            a, d, p = entry.split(b'\t', 2)
            require(a.isdigit() and d.isdigit(), 'binary changes require separate review')
            total += int(a) + int(d)
            paths.append(p.decode('utf-8', 'strict'))
    require(sorted(paths) == sorted(changed) and 0 < total <= MAX_CHANGED_LINES, 'diff scope/size mismatch')
    git(repo, 'diff', '--check', *common, identity.target, identity.source)
    return {'changed_paths': sorted(changed), 'changed_lines': total}


def prepare(identity, metadata, destination):
    validate_metadata(identity, metadata)
    destination = Path(destination)
    destination.mkdir(mode=0o700, parents=False, exist_ok=False)
    repo = destination/'objects'
    repo.mkdir(mode=0o700)
    git(repo, 'init', '--bare', '--initial-branch=target')
    git(repo, 'fetch', '--no-tags', '--no-recurse-submodules', REPO,
        f'refs/merge-requests/{identity.iid}/head:refs/heads/candidate',
        'refs/heads/develop:refs/heads/target')
    report = diff_paths(repo, identity)
    bundle = destination/'source.bundle'
    git(repo, 'bundle', 'create', str(bundle.resolve()), 'refs/heads/candidate', 'refs/heads/target')
    require(0 < bundle.stat().st_size <= MAX_BUNDLE, 'bundle size')
    git(repo, 'bundle', 'verify', str(bundle.resolve()))
    bundle.chmod(0o400)
    report.update(identity=identity.__dict__, bundle_sha256=hashlib.sha256(bundle.read_bytes()).hexdigest())
    (destination/'candidate.json').write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')
    return report


def read_at(rootfd, relative, limit):
    """Open every directory and final file with NOFOLLOW; never traverse candidate links."""
    parts = relative.split('/')
    require(all(p not in ('', '.', '..') for p in parts), 'unsafe path')
    fd = os.dup(rootfd)
    try:
        for part in parts[:-1]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
        leaf = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
        with os.fdopen(leaf, 'rb') as stream:
            info = os.fstat(stream.fileno())
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and 0 < info.st_size <= limit,
                    'unsafe artifact type or size: '+relative)
            data = stream.read(limit+1)
            after = os.fstat(stream.fileno())
            require(len(data) == info.st_size <= limit and
                    (info.st_size, info.st_mtime_ns, info.st_ctime_ns) ==
                    (after.st_size, after.st_mtime_ns, after.st_ctime_ns), 'artifact changed: '+relative)
            return data
    finally:
        os.close(fd)


def verify_junit(files, minimum=28, *, expect_failure=False):
    counts = dict(tests=0, failures=0, errors=0, skipped=0)
    identities = set()
    for p in sorted(files.glob('TEST-*.xml')):
        root = ET.parse(p).getroot()
        require(root.tag == 'testsuite', 'JUnit root')
        suite = dict(tests=0, failures=0, errors=0, skipped=0)
        for case in root.findall('testcase'):
            key = (case.get('classname'), case.get('name'))
            require(all(key) and key not in identities, 'JUnit duplicate/missing identity')
            identities.add(key)
            suite['tests'] += 1
            for tag, count in (('failure','failures'),('error','errors'),('skipped','skipped')):
                suite[count] += case.find(tag) is not None
        for name, count in suite.items():
            require(root.get(name) == str(count), 'JUnit inconsistent totals')
            counts[name] += count
    failed = counts['failures'] + counts['errors']
    require(counts['tests'] >= minimum and counts['skipped'] == 0 and
            (failed > 0 if expect_failure else failed == 0), 'JUnit gate failed')
    return counts


def verify_apk(path):
    with zipfile.ZipFile(path) as z:
        entries = z.infolist()
        require(0 < len(entries) <= 20000 and sum(i.file_size for i in entries) <= 256*MIB,
                'APK expanded size/count')
        names = [i.filename for i in entries]
        require('AndroidManifest.xml' in names and len(names) == len(set(names)), 'APK structure')
        require(all(i.file_size <= 128*MIB and not (i.flag_bits & 1) for i in entries), 'APK entry limits')
        require(z.testzip() is None, 'APK CRC')


def collect(source, destination, *, retained=False):
    """Call ONLY after independently confirmed service cleanup. No trust in scratch paths.
    This validates bounded evidence structure, not the honesty of candidate-controlled tests.
    """
    source, destination = Path(source), Path(destination)
    # Parent is a caller-created private scratch root; source is its evidence child.
    require(source.name in (('artifacts',) if retained else ('evidence', 'offline-evidence')), 'expected evidence directory')
    parent = os.open(source.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        root = os.open(source.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    finally:
        os.close(parent)
    try:
        require(set(os.listdir(root)) == {p.split('/')[0] for p in FILES} | {'junit'} |
                ({'SHA256SUMS'} if retained else set()), 'unexpected evidence root entries')
        for sub in ('apk', 'lint'):
            fd = os.open(sub, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=root)
            try:
                require(set(os.listdir(fd)) == {p.split('/')[1] for p in FILES if p.startswith(sub+'/')}, 'unexpected '+sub+' entries')
            finally:
                os.close(fd)
        fd = os.open('junit', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=root)
        try:
            names = sorted(os.listdir(fd))
        finally:
            os.close(fd)
        require(0 < len(names) <= 256 and all(TEST.fullmatch(n) for n in names), 'JUnit inventory')
        files = FILES | {'junit/'+n: 2*MIB for n in names}
        destination.mkdir(mode=0o700, parents=False, exist_ok=False)
        total, manifest = 0, {}
        for relative, limit in sorted(files.items()):
            data = read_at(root, relative, min(limit, MAX_ARTIFACTS-total))
            total += len(data)
            target = destination/relative
            target.parent.mkdir(mode=0o700, exist_ok=True)
            with target.open('xb') as f:
                f.write(data)
            target.chmod(0o600)
            manifest[relative] = hashlib.sha256(data).hexdigest()
        if retained:
            expected_manifest = ''.join(f'{v}  {k}\n' for k,v in sorted(manifest.items())).encode()
            require(read_at(root,'SHA256SUMS',MIB)==expected_manifest,'retained manifest changed')
    finally:
        os.close(root)
    counts = verify_junit(destination/'junit')
    require(json.loads((destination/'jvm-summary.txt').read_text().splitlines()[0]) == counts, 'JUnit summary mismatch')
    lint = ET.parse(destination/'lint/lint-results-devDebug.xml').getroot()
    require(lint.tag == 'issues' and not any(i.get('severity','').lower() in ('error','fatal') for i in lint.findall('issue')), 'Lint errors')
    for path in (destination/'apk').iterdir():
        verify_apk(path)
    (destination/'SHA256SUMS').write_text(''.join(f'{v}  {k}\n' for k,v in sorted(manifest.items())))
    return {'jvm': counts, 'artifact_bytes': total, 'artifact_count': len(manifest),
            'manifest_sha256': hashlib.sha256((destination/'SHA256SUMS').read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='operation', required=True)
    p = sub.add_parser('prepare')
    p.add_argument('--approval', type=Path, required=True)
    p.add_argument('--metadata', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p = sub.add_parser('validate')
    p.add_argument('--approval', type=Path, required=True)
    p.add_argument('--metadata', type=Path, required=True)
    p = sub.add_parser('collect')
    p.add_argument('--evidence', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = parser.parse_args()
    if a.operation == 'prepare':
        result = prepare(Identity.parse(strict_json(a.approval)), strict_json(a.metadata), a.output)
    elif a.operation == 'validate':
        identity = Identity.parse(strict_json(a.approval))
        result = {'source_branch': validate_metadata(identity, strict_json(a.metadata)), 'identity': identity.__dict__}
    else:
        result = collect(a.evidence, a.output)
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError, ET.ParseError, zipfile.BadZipFile) as exc:
        sys.exit('STOP: '+str(exc))
