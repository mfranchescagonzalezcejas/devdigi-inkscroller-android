"""Controller-side attempt journal and orchestration. No CLI or credential loading.
Only a separately deployed trusted adapter may supply reader/publisher/authority.
Candidate SCM, worker output and local hook receipts are not such adapters.
"""
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile

from mr_contract import BRANCH, Identity, Rejected, require, strict_json
from status_contract import (Binding, TERMINAL, active, authorize, authorize_stale_target_cancel,
                             begin, controller, fields, inventory, positive, terminal)

MAX_ATTEMPTS = 64


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def private(path, directory=False):
    info = path.lstat()
    require((stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode))
            and info.st_uid == os.getuid() and not info.st_mode & 0o077
            and (directory or info.st_nlink == 1), 'unsafe journal path')


def restore_binding(data):
    require(isinstance(data, dict) and data.get('schema') == 2, 'binding schema')
    b = Binding(Identity.parse(data['identity']), data['ref'],
                data['build_number'], data['publisher_id'])
    require(data == b.exact(), 'journal binding mismatch')
    return b


class Journal:
    """Private controller-owned root. One project lock spans read/plan/POST/readback.
    Atomic fsync/replace persists intent before each irreversible API operation.
    This is not a security boundary against a compromised controller UID.
    """
    def __init__(self, root):
        self.root = Path(root)
        require(self.root.is_absolute() and self.root.resolve(strict=True) == self.root,
                'journal root must be canonical')
        private(self.root, True)

    @staticmethod
    def lineage_filename(project, source, ref):
        require(positive(project) and isinstance(source, str) and
                re.fullmatch(r'[0-9a-f]{40}', source) is not None and
                isinstance(ref, str) and BRANCH.fullmatch(ref) is not None,
                'journal lineage identity')
        key = hashlib.sha256(encoded([project,source,ref])).hexdigest()
        return key+'.json'

    def lineage_path(self, project, source, ref):
        return self.root/self.lineage_filename(project,source,ref)

    def load_latest_lineage(self, project, iid, source, ref):
        """Return the validated latest binding and journal for an owner-selected lineage."""
        with self.lineage_locked(project,source,ref) as path:
            require(path.exists() and not path.is_symlink(),
                    'retry journal unavailable')
            private(path)
            data = strict_json(path)
            require(isinstance(data,dict) and isinstance(data.get('attempts'),list) and
                    data['attempts'], 'retry journal attempts unavailable')
            last_binding = restore_binding(data['attempts'][-1].get('binding'))
            require((last_binding.identity.project,last_binding.identity.iid,
                     last_binding.identity.source,last_binding.ref) ==
                    (project,iid,source,ref), 'retry journal lineage mismatch')
            rows = self.load(path,last_binding)
            return last_binding,rows

    @contextmanager
    def lineage_locked(self, project, source, ref):
        private(self.root, True)
        fd = os.open(self.root/'project.lock', os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
        with os.fdopen(fd, 'rb+') as lock:
            info = os.fstat(lock.fileno())
            require(stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid() and
                    not info.st_mode & 0o077 and info.st_nlink == 1, 'unsafe project lock')
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            # Same source/ref must never acquire two independent histories, even across MR IDs.
            yield self.lineage_path(project,source,ref)

    @contextmanager
    def locked(self, binding):
        with self.lineage_locked(binding.identity.project,binding.identity.source,binding.ref) as path:
            yield path

    def load(self, path, binding):
        if not path.exists() and not path.is_symlink():
            return []
        private(path)
        data = strict_json(path)
        require(isinstance(data, dict) and set(data) == {'schema','attempts'} and data['schema'] == 2,
                'journal schema')
        rows = data['attempts']
        require(isinstance(rows, list) and 0 < len(rows) <= MAX_ATTEMPTS, 'journal attempt count')
        previous = None
        for row in rows:
            require(isinstance(row, dict) and set(row) == {'binding','phase','plan','job_id','pipeline_id','response_id','proof'}, 'journal row schema')
            b = restore_binding(row['binding'])
            require((b.identity.iid,b.identity.source,b.ref,b.publisher_id) ==
                    (binding.identity.iid,binding.identity.source,binding.ref,binding.publisher_id), 'journal lineage mismatch')
            phase, plan = row['phase'], row['plan']
            require(phase in ('start_intent','running','finish_intent','terminal'), 'journal phase')
            pid, jid = row['pipeline_id'], row['job_id']
            require(row['response_id'] is None or positive(row['response_id']), 'journal response identity')
            if phase == 'start_intent':
                require(jid is None and (pid is None or positive(pid)) and row['proof'] is None and
                        plan == fields(b,'running',pid), 'start intent schema')
            else:
                require(positive(pid) and positive(jid), 'journal job identity')
                require(row['response_id'] in (None,jid), 'journal response mismatch')
                if phase == 'running':
                    require(row['proof'] is None and plan == fields(b,'running',pid), 'running schema')
                else:
                    require(isinstance(row['proof'],str) and len(row['proof']) == 64 and
                            all(c in '0123456789abcdef' for c in row['proof']) and
                            plan.get('state') in TERMINAL and plan == fields(b,plan['state'],pid), 'terminal schema')
            if previous is not None:
                prior, old = previous
                require(old['phase'] == 'terminal' and b.build_number > prior.build_number and
                        pid == old['pipeline_id'] and
                        (jid is None or jid > old['job_id']), 'journal attempt ordering')
            previous = (b,row)
        return rows

    def save(self, path, rows):
        payload = encoded({'schema':2,'attempts':rows})
        require(len(payload) <= 1024**2, 'journal size')
        fd, tmp = tempfile.mkstemp(prefix='.attempt-',dir=self.root)
        try:
            with os.fdopen(fd,'wb') as f:
                f.write(payload); f.flush(); os.fsync(f.fileno())
            os.replace(tmp,path)
            directory = os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
            try: os.fsync(directory)
            finally: os.close(directory)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)


class Coordinator:
    """Authority.record/evidence must read authenticated controller-owned results.
    Reader and publisher must be bound to the reviewed deployment, not MR files.
    Calling this API from arbitrary JSON cannot establish execution authority.
    """
    def __init__(self, journal, reader, publisher, authority):
        self.journal, self.reader, self.publisher, self.authority = journal, reader, publisher, authority

    def authorized(self,b,pid=None,*,allow_stale_target_cancel=False):
        snapshot=self.reader.snapshot(b); user=self.reader.current_user()
        try:
            authorize(b,**snapshot,user=user,pipeline_id=pid)
            return False
        except Rejected:
            if not allow_stale_target_cancel: raise
            authorize_stale_target_cancel(b,**snapshot,user=user,pipeline_id=pid)
            return True

    def remote(self,b):
        statuses,pipelines = self.reader.status_inventory(b)
        pipe,jobs = inventory(b,statuses,pipelines)
        require(len(statuses) == len(jobs), 'unexpected other status context')
        return statuses,pipelines,pipe,jobs

    @staticmethod
    def prior_jobs(rows,jobs):
        require(len(rows) == len(jobs), 'unexpected job history')
        for row,job in zip(rows,jobs):
            b = restore_binding(row['binding'])
            require(row['phase'] == 'terminal' and job['id'] == row['job_id'] and
                    job['pipeline_id'] == row['pipeline_id'] and job['target_url'] == b.url and
                    job['status'] == row['plan']['state'], 'prior terminal job changed')

    @staticmethod
    def current(rows,b,phase=None):
        require(rows and rows[-1]['binding'] == b.exact() and
                (phase is None or rows[-1]['phase'] == phase), 'attempt not current or wrong phase')
        return rows[-1]

    def post_once(self,path,rows,b):
        row = rows[-1]
        # Intent is durable before POST. Never call this from recovery.
        expected = row['job_id'] if row['phase'] == 'finish_intent' else None
        response = self.publisher.post(b,row['plan'],expected)
        require(positive(response.get('id')) and (expected is None or response['id'] == expected), 'POST response identity')
        row['response_id'] = response['id']
        self.journal.save(path,rows)
        return self.readback(path,rows,b)

    def readback(self,path,rows,b):
        row = self.current(rows,b)
        phase = row['phase']
        statuses,pipelines,pipe,jobs = self.remote(b)
        require(pipe is not None and jobs, 'intent outcome not observed; no POST retry')
        self.prior_jobs(rows[:-1],jobs[:-1])
        pid,jid = pipe['id'],jobs[-1]['id']
        require(row['pipeline_id'] in (None,pid) and row['job_id'] in (None,jid) and
                row['response_id'] in (None,jid), 'readback differs from recorded identity')
        active(b,statuses,pipelines,jid,pid,state=row['plan']['state'])
        self.authorized(b,pid,allow_stale_target_cancel=row['plan']['state']=='canceled')
        record = self.authority.record(b)
        if phase in ('finish_intent','terminal'):
            controller(b,record,finished=True)
            proof = hashlib.sha256(encoded([record,self.authority.evidence(b)])).hexdigest()
            require(proof == row['proof'],'terminal controller proof changed')
        else:
            controller(b,record,finished=record.get('building') is False)
        row.update(phase='running' if phase in ('start_intent','running') else 'terminal',
                   pipeline_id=pid,job_id=jid,plan=fields(b,row['plan']['state'],pid))
        self.journal.save(path,rows)
        return dict(row)

    def start(self,b,*,retry=False):
        with self.journal.locked(b) as path:
            rows = self.journal.load(path,b)
            self.authorized(b)
            record = self.authority.record(b)
            statuses,pipelines,pipe,jobs = self.remote(b)
            pid = None
            if rows:
                old = rows[-1]; prior = restore_binding(old['binding'])
                require(retry is True and old['phase'] == 'terminal' and len(rows) < MAX_ATTEMPTS and
                        b.build_number > prior.build_number,
                        'explicit controller retry required; pending intents need recovery')
                self.prior_jobs(rows,jobs)
                pid = old['pipeline_id']
                active(prior,statuses,pipelines,old['job_id'],pid,state=old['plan']['state'])
                self.authorized(b,pid)
                controller(b,record,finished=False)
                plan = fields(b,'running',pid)
            else:
                require(retry is False, 'retry without retained history')
                plan = begin(b,record,statuses,pipelines)
            self.authorized(b,pid)
            rows.append(dict(binding=b.exact(),phase='start_intent',plan=plan,job_id=None,
                             pipeline_id=pid,response_id=None,proof=None))
            self.journal.save(path,rows)
            return self.post_once(path,rows,b)

    def finish(self,b):
        with self.journal.locked(b) as path:
            rows = self.journal.load(path,b)
            row = self.current(rows,b,'running')
            stale_target = self.authorized(b,row['pipeline_id'],allow_stale_target_cancel=True)
            statuses,pipelines,pipe,jobs = self.remote(b)
            self.prior_jobs(rows[:-1],jobs[:-1])
            record,evidence = self.authority.record(b),self.authority.evidence(b)
            stale_before_plan = self.authorized(b,row['pipeline_id'],allow_stale_target_cancel=True)
            if stale_before_plan and not stale_target:
                stale_target = True
                statuses,pipelines,_,jobs = self.remote(b)
            plan = terminal(b,record,evidence,statuses,pipelines,row['job_id'],row['pipeline_id'],
                            stale_target=stale_target)
            stale_after = self.authorized(b,row['pipeline_id'],allow_stale_target_cancel=True)
            if stale_after and not stale_target:
                stale_target = True
                statuses,pipelines,_,jobs = self.remote(b)
                plan = terminal(b,record,evidence,statuses,pipelines,row['job_id'],row['pipeline_id'],
                                stale_target=True)
            row.update(phase='finish_intent',plan=plan,response_id=None,
                       proof=hashlib.sha256(encoded([record,evidence])).hexdigest())
            self.journal.save(path,rows)
            return self.post_once(path,rows,b)

    def recover(self,b):
        """Read-only remote reconciliation; missing or inconsistent data blocks.
        No blind POST, even if a prior request appears not to have landed.
        """
        with self.journal.locked(b) as path:
            rows = self.journal.load(path,b)
            self.current(rows,b)
            return self.readback(path,rows,b)
