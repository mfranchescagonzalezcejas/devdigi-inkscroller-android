"""Owner-issued, host-local one-use authorization for an ordinary CI retry.

This module is imported only by the trusted host runtime. The owner command
must be run from the pinned host deployment, outside candidate SCM/workspaces.
No Jenkins cause, request field, environment variable, or agent file authorizes
a retry. The owner and dispatcher share the host UID; this is not protection
against compromise of that trusted host account.
"""
import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import secrets
import stat
import subprocess
import sys
import time
from dataclasses import replace

from mr_contract import BRANCH, Identity, PROJECT, Rejected, require, strict_json
from status_contract import Binding, OWNER, TERMINAL, positive
from status_coordinator import Journal, encoded, private, restore_binding

AUTHORIZATION_TTL = 600
AUTHORIZATION_ID = re.compile(r'[a-f0-9]{32}\Z')
MAX_RECORD = 16 * 1024
STORE_NAME = 'retry-authorizations'


def issuer_identity():
    uid = os.getuid()
    effective_uid = os.geteuid()
    require(uid > 0 and effective_uid == uid, 'owner host identity required')
    try:
        name = pwd.getpwuid(uid).pw_name
    except KeyError as exc:
        raise Rejected('owner host identity unavailable') from exc
    require(isinstance(name, str) and name and '\n' not in name and '\r' not in name,
            'owner host identity mismatch')
    return dict(uid=uid, username=name, source='local-host-admin')


def candidate_identity(binding):
    require(isinstance(binding, Binding), 'retry binding required')
    i = binding.identity
    return dict(project=i.project, mr=i.iid, owner=i.owner,
                source_sha=i.source, target_sha=i.target, tree_sha=i.tree,
                ref=binding.ref, build_number=binding.build_number,
                publisher_id=binding.publisher_id)


def previous_identity(row):
    require(isinstance(row, dict) and row.get('phase') == 'terminal',
            'previous attempt must be terminal')
    binding = restore_binding(row.get('binding'))
    state = row.get('plan', {}).get('state')
    require(state in TERMINAL and positive(row.get('pipeline_id')) and
            positive(row.get('job_id')) and
            row.get('response_id') == row.get('job_id'),
            'previous terminal identity incomplete')
    return binding, dict(build_number=binding.build_number,
                         pipeline_id=row['pipeline_id'], job_id=row['job_id'],
                         state=state)


class RetryAuthorizationStore:
    """Private host store for one-use owner retry permits and audit records."""

    def __init__(self, runtime_root):
        self.runtime_root = Path(runtime_root)
        require(self.runtime_root.is_absolute() and
                self.runtime_root.resolve(strict=True) == self.runtime_root,
                'retry authorization runtime root')
        private(self.runtime_root, True)
        self.authorization_root = self.runtime_root / STORE_NAME
        self.pending_root = self.authorization_root / 'pending'
        self.consumed_root = self.authorization_root / 'consumed'

    @staticmethod
    def confirmation_phrase(binding, previous_row):
        c = candidate_identity(binding)
        previous_binding, previous = previous_identity(previous_row)
        RetryAuthorizationStore._same_lineage(binding,previous_binding)
        return (f"AUTHORIZE RETRY MR!{c['mr']} BUILD {c['build_number']} "
                f"SOURCE {c['source_sha']} TARGET {c['target_sha']} "
                f"PRIOR BUILD {previous['build_number']} "
                f"PIPELINE {previous['pipeline_id']} JOB {previous['job_id']} "
                f"STATUS {previous['state']}")

    @staticmethod
    def _time(value):
        require(type(value) is int and value > 0, 'authorization clock')
        return value

    def _ensure_storage(self):
        if not self.authorization_root.exists() and not self.authorization_root.is_symlink():
            os.mkdir(self.authorization_root, 0o700)
            self._sync_directory(self.runtime_root)
        private(self.authorization_root, True)
        for directory in (self.pending_root, self.consumed_root):
            if not directory.exists() and not directory.is_symlink():
                os.mkdir(directory, 0o700)
                self._sync_directory(self.authorization_root)
            private(directory, True)

    @staticmethod
    def _sync_directory(path):
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    @contextmanager
    def _locked(self, *, create=False):
        if create:
            self._ensure_storage()
        else:
            require(self.authorization_root.exists() and
                    not self.authorization_root.is_symlink(),
                    'retry authorization unavailable')
            private(self.authorization_root, True)
            private(self.pending_root, True)
            private(self.consumed_root, True)
        lock_path = self.authorization_root / 'authorization.lock'
        fd = os.open(lock_path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW |
                     os.O_NONBLOCK, 0o600)
        with os.fdopen(fd, 'rb+') as lock:
            info = os.fstat(lock.fileno())
            require(stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid() and
                    stat.S_IMODE(info.st_mode) == 0o600 and info.st_nlink == 1,
                    'unsafe retry authorization lock')
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise Rejected('retry authorization store busy') from exc
            yield

    @staticmethod
    def _record_path(directory, authorization_id):
        require(isinstance(authorization_id, str) and
                AUTHORIZATION_ID.fullmatch(authorization_id) is not None,
                'retry authorization ID')
        return directory / (authorization_id + '.json')

    @staticmethod
    def _write_exclusive(path, record):
        payload = encoded(record)
        require(0 < len(payload) <= MAX_RECORD, 'retry authorization size')
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                     os.O_NOFOLLOW, 0o600)
        try:
            with os.fdopen(fd, 'wb') as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            RetryAuthorizationStore._sync_directory(path.parent)
        except Exception:
            # Keep any partial record as a fail-closed audit artifact. Never
            # overwrite or silently remove an authorization after an error.
            raise

    @staticmethod
    def _read(path):
        private(path)
        require(path.stat().st_size <= MAX_RECORD, 'retry authorization size')
        return strict_json(path)

    @staticmethod
    def _validate_record(path, record, *, consumed):
        base={'schema','authorization_id','candidate','previous','issuer',
              'issued_at','expires_at'}
        expected=base|({'consumed_at','consumed_binding'} if consumed else set())
        require(isinstance(record,dict) and set(record)==expected and
                record.get('schema')==1 and
                record.get('authorization_id')==path.stem and
                AUTHORIZATION_ID.fullmatch(path.stem) is not None,
                'retry authorization record schema')
        candidate=record['candidate']
        require(isinstance(candidate,dict) and
                set(candidate)=={'project','mr','owner','source_sha','target_sha',
                                 'tree_sha','ref','build_number','publisher_id'} and
                all(positive(candidate.get(k)) for k in
                    ('project','mr','owner','build_number','publisher_id')) and
                candidate['project']==PROJECT and candidate['owner']==OWNER and
                all(isinstance(candidate.get(k),str) and
                    re.fullmatch(r'[0-9a-f]{40}',candidate[k]) is not None
                    for k in ('source_sha','target_sha','tree_sha')) and
                isinstance(candidate.get('ref'),str) and
                BRANCH.fullmatch(candidate['ref']) is not None,
                'retry authorization candidate schema')
        previous=record['previous']
        require(isinstance(previous,dict) and
                set(previous)=={'build_number','pipeline_id','job_id','state'} and
                all(positive(previous.get(k)) for k in
                    ('build_number','pipeline_id','job_id')) and
                previous.get('state') in TERMINAL and
                candidate['build_number']>previous['build_number'],
                'retry authorization previous attempt schema')
        issuer=record['issuer']
        require(isinstance(issuer,dict) and
                set(issuer)=={'uid','username','source'} and
                positive(issuer.get('uid')) and
                isinstance(issuer.get('username'),str) and bool(issuer['username']) and
                '\n' not in issuer['username'] and '\r' not in issuer['username'] and
                issuer.get('source')=='local-host-admin',
                'retry authorization issuer schema')
        issued_at,expires_at=record['issued_at'],record['expires_at']
        require(type(issued_at) is int and issued_at>0 and
                type(expires_at) is int and expires_at-issued_at==AUTHORIZATION_TTL,
                'retry authorization lifetime schema')
        if consumed:
            binding=record['consumed_binding']
            identity=Identity.parse(dict(project=candidate['project'],
                                         iid=candidate['mr'],owner=candidate['owner'],
                                         source=candidate['source_sha'],
                                         target=candidate['target_sha'],
                                         tree=candidate['tree_sha']))
            expected_binding=Binding(identity,candidate['ref'],
                                     candidate['build_number'],
                                     candidate['publisher_id']).exact()
            require(type(record['consumed_at']) is int and
                    issued_at<=record['consumed_at']<expires_at and
                    binding==expected_binding,
                    'retry authorization consumption schema')
        return record

    def _records(self, directory):
        paths = sorted(directory.iterdir(), key=lambda item: item.name)
        require(len(paths) <= 1024, 'retry authorization inventory limit')
        records = []
        for path in paths:
            require(path.name.endswith('.json') and
                    AUTHORIZATION_ID.fullmatch(path.name[:-5]) is not None,
                    'retry authorization inventory name')
            record=self._read(path)
            self._validate_record(path,record,consumed=directory==self.consumed_root)
            records.append((path,record))
        return records

    @staticmethod
    def _same_lineage(binding, previous_binding):
        left, right = binding.identity, previous_binding.identity
        require((left.project, left.iid, left.owner, left.source, left.tree,
                 binding.ref, binding.publisher_id) ==
                (right.project, right.iid, right.owner, right.source, right.tree,
                 previous_binding.ref, previous_binding.publisher_id),
                'retry authorization lineage mismatch')
        require(binding.build_number > previous_binding.build_number,
                'retry build number must increase')

    @classmethod
    def _expected_previous(cls, row):
        binding, previous = previous_identity(row)
        return binding, previous

    def _journal_candidate(self, journal, *, project, mr, source_sha, ref,
                           target_sha, build_number):
        previous_binding, rows = journal.load_latest_lineage(
            project,mr,source_sha,ref)
        previous_row = rows[-1]
        previous_binding, _ = self._expected_previous(previous_row)
        require(previous_binding.identity.iid == mr,
                'retry journal MR mismatch')
        binding = Binding(replace(previous_binding.identity,target=target_sha),
                          ref,build_number,previous_binding.publisher_id)
        self._same_lineage(binding,previous_binding)
        return binding, previous_row

    def preview_from_journal(self, journal, *, project, mr, source_sha, ref,
                             target_sha, build_number):
        binding, previous_row = self._journal_candidate(
            journal,project=project,mr=mr,source_sha=source_sha,ref=ref,
            target_sha=target_sha,build_number=build_number)
        return binding, previous_row

    def issue(self, binding, previous_row, *, confirmation, now=None):
        previous_binding, previous = self._expected_previous(previous_row)
        self._same_lineage(binding, previous_binding)
        require(confirmation == self.confirmation_phrase(binding,previous_row),
                'explicit owner confirmation required')
        current_issuer = issuer_identity()
        issued_at = self._time(int(time.time()) if now is None else now)
        authorization_id = secrets.token_hex(16)
        candidate = candidate_identity(binding)
        record = dict(schema=1, authorization_id=authorization_id,
                      candidate=candidate, previous=previous,
                      issuer=current_issuer, issued_at=issued_at,
                      expires_at=issued_at + AUTHORIZATION_TTL)

        with self._locked(create=True):
            for directory in (self.pending_root, self.consumed_root):
                for _, existing in self._records(directory):
                    require(existing.get('candidate') != candidate,
                            'retry authorization already issued for this build')
                    if existing.get('previous') == previous:
                        if (directory == self.pending_root and
                                existing['expires_at'] > issued_at):
                            raise Rejected('another retry authorization is pending')
                        require(binding.build_number >
                                existing['candidate']['build_number'],
                                'retry build number does not exceed prior authorization')
            path = self._record_path(self.pending_root, authorization_id)
            self._write_exclusive(path, record)
        return record

    def issue_from_journal(self, journal, *, project, mr, source_sha, ref,
                           target_sha, build_number, confirmation, now=None):
        with journal.lineage_locked(project,source_sha,ref) as path:
            require(path.exists() and not path.is_symlink(),
                    'retry journal unavailable')
            private(path)
            data=strict_json(path)
            require(isinstance(data,dict) and isinstance(data.get('attempts'),list) and
                    data['attempts'], 'retry journal attempts unavailable')
            previous_binding=restore_binding(data['attempts'][-1].get('binding'))
            require((previous_binding.identity.project,previous_binding.identity.iid,
                     previous_binding.identity.source,previous_binding.ref) ==
                    (project,mr,source_sha,ref), 'retry journal lineage mismatch')
            rows=journal.load(path,previous_binding)
            previous_row=rows[-1]
            binding=Binding(replace(previous_binding.identity,target=target_sha),
                            ref,build_number,previous_binding.publisher_id)
            return self.issue(binding,previous_row,confirmation=confirmation,now=now)

    def consume(self, binding, previous_row, *, now=None):
        previous_binding, previous = self._expected_previous(previous_row)
        self._same_lineage(binding, previous_binding)
        candidate = candidate_identity(binding)
        expected_issuer = issuer_identity()
        current = self._time(int(time.time()) if now is None else now)

        with self._locked():
            pending = [(path, record) for path, record in
                       self._records(self.pending_root)
                       if record.get('candidate') == candidate]
            consumed = [(path, record) for path, record in
                        self._records(self.consumed_root)
                        if record.get('candidate') == candidate]
            require(not consumed, 'retry authorization replay')
            require(len(pending) == 1,
                    'unique owner retry authorization required')
            pending_path, record = pending[0]
            require(isinstance(record, dict) and
                    set(record) == {'schema','authorization_id','candidate',
                                    'previous','issuer','issued_at','expires_at'} and
                    record.get('schema') == 1 and
                    record.get('authorization_id') == pending_path.stem and
                    record.get('candidate') == candidate and
                    record.get('previous') == previous and
                    record.get('issuer') == expected_issuer and
                    type(record.get('issued_at')) is int and
                    type(record.get('expires_at')) is int and
                    record['expires_at'] - record['issued_at'] == AUTHORIZATION_TTL and
                    record['issued_at'] <= current < record['expires_at'],
                    'retry authorization identity, issuer, or expiry mismatch')

            authorization_id = record['authorization_id']
            consumed_path = self._record_path(self.consumed_root,
                                              authorization_id)
            consumed_record = dict(record, consumed_at=current,
                                   consumed_binding=binding.exact())
            self._write_exclusive(consumed_path, consumed_record)
            # The durable consumed record is created first. A crash before this
            # unlink leaves both records, and future use fails closed on the
            # consumed record; the audit is never lost or overwritten.
            private(pending_path)
            pending_path.unlink()
            self._sync_directory(self.pending_root)
        return consumed_record

    def pending_path(self, authorization_id):
        return self._record_path(self.pending_root, authorization_id)

    def is_consumed(self, authorization_id):
        return self.read_consumed(authorization_id) is not None

    def read_consumed(self, authorization_id):
        path = self._record_path(self.consumed_root, authorization_id)
        if not path.exists() and not path.is_symlink():
            return None
        with self._locked():
            if not path.exists() and not path.is_symlink():
                return None
            record = self._read(path)
            return self._validate_record(path,record,consumed=True)


def _trusted_deployment():
    """Require this CLI to run from the current pinned dispatcher deployment."""
    from runtime_identity import expected_runtime_argv, read_systemd_snapshot, verify_service

    verify_service()
    properties = read_systemd_snapshot()
    argv = expected_runtime_argv(properties['ExecStart'])
    deployment = Path(argv[4]).resolve(strict=True).parents[2]
    runtime_root = Path(argv[6])
    pin = argv[8]
    module = Path(__file__).resolve(strict=True)
    require(module.is_relative_to(deployment) and
            runtime_root == Path.home() / '.devdigi-inkscroller-ci' / 'runtime-v2',
            'retry issuer is not in the trusted host deployment')
    manifest = deployment / 'SHA256SUMS'
    private(module)
    private(manifest)
    require(hashlib.sha256(manifest.read_bytes()).hexdigest() == pin,
            'trusted deployment manifest pin mismatch')
    relative=module.relative_to(deployment).as_posix()
    manifest_entries={}
    for line in manifest.read_text(encoding='ascii').splitlines():
        match=re.fullmatch(r'([a-f0-9]{64})  (.+)',line)
        require(match is not None,'trusted deployment manifest format')
        checksum,name=match.groups()
        require(name not in manifest_entries,'trusted deployment manifest duplicate')
        manifest_entries[name]=checksum
    require(relative in manifest_entries and
            hashlib.sha256(module.read_bytes()).hexdigest()==manifest_entries[relative],
            'retry issuer is not manifest-pinned')
    result = subprocess.run(['/usr/bin/sha256sum','--check','--strict','SHA256SUMS'],
                            cwd=deployment, stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            timeout=60, check=False)
    require(result.returncode == 0, 'trusted deployment integrity check failed')
    return runtime_root


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest='operation', required=True)
    issue = subparsers.add_parser('issue', help='owner-only one-use retry authorization')
    issue.add_argument('--mr', type=int, required=True)
    issue.add_argument('--source-sha', required=True)
    issue.add_argument('--ref', required=True)
    issue.add_argument('--target-sha', required=True)
    issue.add_argument('--build-number', type=int, required=True)
    args = parser.parse_args(argv)
    require(sys.stdin.isatty(), 'owner retry authorization requires an interactive host terminal')
    runtime_root = _trusted_deployment()
    journal = Journal(runtime_root / 'journal')
    store = RetryAuthorizationStore(runtime_root)
    binding, previous = store.preview_from_journal(
        journal, project=PROJECT, mr=args.mr, source_sha=args.source_sha,
        ref=args.ref, target_sha=args.target_sha, build_number=args.build_number)
    phrase = store.confirmation_phrase(binding,previous)
    print(f"Candidate: MR !{binding.identity.iid}; source {binding.identity.source}; "
          f"target {binding.identity.target}; ref {binding.ref}; build {binding.build_number}")
    print(f"Prior terminal pipeline/job: {previous['pipeline_id']}/{previous['job_id']}")
    print(f"Owner: {issuer_identity()['username']} (UID {os.getuid()})")
    print(f"Type exactly to issue one permit: {phrase}")
    confirmation = input('> ')
    authorization = store.issue_from_journal(
        journal, project=PROJECT, mr=args.mr, source_sha=args.source_sha,
        ref=args.ref, target_sha=args.target_sha, build_number=args.build_number,
        confirmation=confirmation)
    print('RETRY_AUTHORIZATION=ISSUED')
    print(f"AUTHORIZATION_ID={authorization['authorization_id']}")
    print(f"EXPIRES_AT={authorization['expires_at']}")


if __name__ == '__main__':
    try:
        main()
    except Rejected as exc:
        reason=re.sub(r'[^A-Z0-9]+','_',str(exc).upper()).strip('_')[:80]
        print(f'RETRY_AUTHORIZATION=BLOCKED:{reason}', file=sys.stderr)
        raise SystemExit(1)
    except (EOFError, OSError, RuntimeError, subprocess.SubprocessError, ValueError):
        print('RETRY_AUTHORIZATION=BLOCKED:OWNER_OPERATION_FAILED', file=sys.stderr)
        raise SystemExit(1)
