#!/usr/bin/env python3
"""Local hook policy and short-lived evidence reuse, not a CI trust boundary."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

MAX_AGE = 900
CONVENTIONAL = re.compile(r'^(feat|fix|chore|refactor|docs|hotfix|test|style|perf|ci|build|revert)(\([a-z][a-z0-9-]*\))?!?: .+|^Revert ".+"$')
REQUIRED = {
    'result.txt', 'context-before.txt', 'context-after.txt', 'gitleaks.txt',
    'gradle.txt', 'jvm-summary.txt', 'validator-tests.txt', 'hook-tests.txt',
    'mr-contract-tests.txt', 'ordinary-runner-tests.txt', 'status-contract-tests.txt',
    'status-coordinator-tests.txt', 'controller-authority-tests.txt', 'evidence-intake-tests.txt', 'evidence-transport-tests.txt', 'attempt-orchestration-tests.txt', 'agent-bridge-tests.txt', 'live-runtime-tests.txt',
    'build-candidates/app-dev-debug.apk',
    'build-candidates/app-dev-debug-androidTest.apk',
}


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def context():
    """Hash selected local inputs; never print their values or file contents."""
    home = Path.home()
    gradle = Path(os.environ.get('GRADLE_USER_HOME') or home / '.gradle')
    paths = [Path('local.properties'), gradle / 'gradle.properties', gradle / 'init.gradle',
             gradle / 'init.gradle.kts', Path('lefthook-local.yml'),
             Path('.gitleaks.toml'), Path('.gitleaksignore')]
    paths += sorted((gradle / 'init.d').glob('*'))
    env = {k: v for k, v in os.environ.items() if k.startswith(('ORG_GRADLE_PROJECT_', 'GITLEAKS_'))
           or k in ('JAVA_HOME', 'JDK_HOME', 'ANDROID_HOME', 'ANDROID_SDK_ROOT',
                    'GRADLE_USER_HOME', 'GRADLE_OPTS', 'JAVA_OPTS', 'JAVA_TOOL_OPTIONS',
                    'JDK_JAVA_OPTIONS', '_JAVA_OPTIONS', 'HOME', 'LANG', 'LC_ALL',
                    'HTTP_PROXY', 'HTTPS_PROXY', 'NO_PROXY', 'http_proxy', 'https_proxy', 'no_proxy')}
    tools = {}
    for name in ('java', 'git', 'python3', 'gitleaks'):
        p = shutil.which(name)
        if not p:
            raise ValueError(f'Missing tool: {name}')
        p = Path(p).resolve()
        st = p.stat()
        tools[name] = [str(p), st.st_size, st.st_mtime_ns]
    data = {'repo': str(Path.cwd().resolve()), 'env': env, 'tools': tools,
            'files': {str(p): digest(p) if p.is_file() else None for p in paths}}
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def push_refs(lines, head):
    """Only validate a single current branch update; never infer a pushed SHA."""
    rows = [line.split() for line in lines if line.strip()]
    if not rows:
        return False
    if len(rows) != 1 or len(rows[0]) != 4:
        raise ValueError('Push exactly one current feature branch at a time')
    local, oid, remote, old = rows[0]
    if (not local.startswith('refs/heads/') or remote != local or
            remote in ('refs/heads/main', 'refs/heads/develop') or oid != head):
        raise ValueError('Only the current feature branch may be pushed; no tags/deletions/protected refs')
    if not re.fullmatch(r'[0-9a-f]{40}', old):
        raise ValueError('Invalid remote object identity')
    return True


def reusable(run, tree, base, ctx, now=None):
    """Fail closed; only the latest local run may be considered by caller."""
    try:
        now = time.time() if now is None else now
        age = now - (run / 'result.txt').stat().st_mtime
        if not 0 <= age <= MAX_AGE:
            return False
        entries = {}
        for line in (run / 'SHA256SUMS').read_text().splitlines():
            match = re.fullmatch(r'([a-f0-9]{64})  \./([^\n]+)', line)
            if not match:
                return False
            checksum, name = match.groups()
            rel = Path(name)
            p = run / rel
            if rel.is_absolute() or '..' in rel.parts or name in entries or not p.is_file():
                return False
            if not p.resolve().is_relative_to(run.resolve()) or p.is_symlink():
                return False
            if digest(p) != checksum:
                return False
            entries[name] = checksum
        if not REQUIRED <= entries.keys() or not any(n.startswith('jvm-reports/TEST-') and n.endswith('.xml') for n in entries):
            return False
        result = dict(line.split('=', 1) for line in (run / 'result.txt').read_text().splitlines())
        expected = {'SOURCE_TREE': tree, 'BASE': base, 'STAGE': 'complete',
                    'EXIT_CODE': '0', 'QUALITY_GATE': 'PASS',
                    'DEVICE_TESTS': 'NOT_EXECUTED', 'LIVE_API_TESTS': 'NOT_EXECUTED', 'RELEASE': 'NOT_EXECUTED'}
        return (all(result.get(k) == v for k, v in expected.items()) and
                result.get('MODE') in ('offline', 'resolve-dependencies') and
                all((run / f'context-{x}.txt').read_text().strip() == ctx for x in ('before', 'after')))
    except (OSError, ValueError, UnicodeError):
        return False


def outgoing_range(old,head,develop):
    if not all(re.fullmatch(r'[0-9a-f]{40}',x) for x in (old,head,develop)):
        raise ValueError('Invalid outgoing history identity')
    return (develop if old=='0'*40 else old)+'..'+head


def scan_outgoing(old,head):
    develop=git('rev-parse','origin/develop')
    revision_range=outgoing_range(old,head,develop)
    if old!='0'*40:
        result=subprocess.run(['git','merge-base','--is-ancestor',old,head],stdin=subprocess.DEVNULL)
        if result.returncode==1:
            revision_range=outgoing_range('0'*40,head,develop)  # rebased feature branch
        elif result.returncode!=0:
            raise ValueError('Remote history unavailable; fetch before pushing')
    subprocess.run(['gitleaks','git','--log-opts=--full-history -m '+revision_range,'--redact','--no-banner','.'],stdin=subprocess.DEVNULL,check=True)
    print('OUTGOING_HISTORY_GITLEAKS=PASS',flush=True)


def pre_push():
    head = git('rev-parse', 'HEAD')
    rows = list(sys.stdin)
    if not push_refs(rows, head):
        return
    if rows[0].split()[0] != git('symbolic-ref', 'HEAD'):
        raise ValueError('Push must name the checked-out branch')
    if git('status', '--porcelain'):
        raise ValueError('Pre-push requires a clean committed candidate')
    scan_outgoing(rows[0].split()[3],head)
    tree = git('rev-parse', 'HEAD^{tree}')
    base = git('merge-base', 'HEAD', 'origin/develop')
    marker = Path(git('rev-parse', '--git-path', 'inkscroller-quality-latest'))
    try:
        run = Path(marker.read_text().strip())
        state = Path(os.environ.get('XDG_STATE_HOME') or Path.home() / '.local/state') / 'devdigi/inkscroller/evidence'
        if run.parent.resolve() == state.resolve() and run.name.startswith('quality-gate.') and reusable(run, tree, base, context()):
            print('LOCAL_QUALITY_EVIDENCE_REUSED=PASS', flush=True)
            print(f'QUALITY_EVIDENCE_DIR={run}', flush=True)
            return
    except (OSError, ValueError):
        pass
    print('LOCAL_QUALITY_EVIDENCE_REUSE=MISS; executing full gate', flush=True)
    subprocess.run(['tools/validate'], stdin=subprocess.DEVNULL, check=True)
    if git('rev-parse', 'HEAD') != head or git('status', '--porcelain'):
        raise ValueError('Candidate changed during pre-push')


def main():
    args = sys.argv[1:]
    if args == ['context']:
        print(context())
    elif args == ['pre-push']:
        pre_push()
    elif len(args) == 2 and args[0] == 'commit-msg':
        first = Path(args[1]).read_text().splitlines()
        if not first or not CONVENTIONAL.fullmatch(first[0]):
            raise ValueError('Expected Conventional Commit type(scope)!: description')
    else:
        raise ValueError('Unknown hook command')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f'Hook stopped: {exc}')
