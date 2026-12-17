"""One-attempt authenticated evidence intake; trusted callers only, no CLI or key custody.
The future controller must authorize enrollment, deliver a unique ephemeral key to
its trusted agent wrapper (not the sandbox), and carry the bounded binary envelope.
"""
import hashlib
import hmac
import io
import os
from pathlib import Path
import stat
import tempfile
import zipfile

from controller_authority import ControllerAuthority, SUITES, sha256
from execution_evidence import directory, digest, verify_success, verify_failure
from mr_contract import FILES, MIB, TEST, read_at, require, MAX_ARTIFACTS
from status_contract import Binding, positive
from status_coordinator import encoded, private

MAX_ENVELOPE = 200*MIB
KINDS = {'pass': ('receipt.json', 'artifacts'),
         'android_jvm': ('failure-receipt.json', 'failure-artifacts')}


def sync_directory(path):
    with directory(path) as fd:
        os.fsync(fd)


def durable_file(path, data):
    with path.open('xb') as f:
        os.fchmod(f.fileno(), 0o600)
        f.write(data); f.flush(); os.fsync(f.fileno())
    sync_directory(path.parent)


def enroll(root, b, reader, deployment):
    """Call from trusted controller after separate fresh MR authorization, before dispatch."""
    root = Path(root)
    authority = ControllerAuthority(root, reader, deployment)
    require(isinstance(b, Binding), 'binding required')
    build = reader.build(b)
    require(isinstance(build, dict) and type(build.get('number')) is int and
            build['number'] == b.build_number and build.get('url') == b.url and
            build.get('building') is True and build.get('result') is None and
            positive(build.get('queueId')) and positive(build.get('timestamp')), 'running build required')
    data = dict(binding=b.exact(), queue_id=build['queueId'], timestamp=build['timestamp'],
                deployment_sha256=deployment)
    run = root/f'MR-{b.identity.iid}-{b.build_number}'
    run.mkdir(mode=0o700, exist_ok=False)
    sync_directory(root)
    durable_file(run/'enrollment.json', encoded(data))
    require(authority.record(b)['building'] is True, 'build ended during enrollment')
    return data


def check_enrollment(b, enrollment):
    require(isinstance(b, Binding) and isinstance(enrollment, dict) and
            set(enrollment) == {'binding','queue_id','timestamp','deployment_sha256'} and
            enrollment['binding'] == b.exact() and positive(enrollment['queue_id']) and
            positive(enrollment['timestamp']) and sha256(enrollment['deployment_sha256']), 'envelope enrollment')


def tag(key, enrollment, kind, payload):
    require(type(key) is bytes and len(key) == 32, 'per-attempt key required')
    require(kind in KINDS and type(payload) is bytes and 0 < len(payload) <= MAX_ENVELOPE, 'envelope size/kind')
    mac = hmac.new(key, b'inkscroller-evidence-v1\0'+encoded([enrollment,kind]), hashlib.sha256)
    mac.update(payload)
    return mac.hexdigest()


def limits(kind, name):
    receipt, folder = KINDS[kind]
    if name == receipt or name == folder+'/SHA256SUMS': return MIB
    if not name.startswith(folder+'/'): return 0
    rel = name[len(folder)+1:]
    if rel.startswith('junit/') and TEST.fullmatch(rel[6:]): return 2*MIB
    if kind == 'pass': return FILES.get(rel,0)
    return 16*MIB if rel == 'service.log' else 0


def replay(kind, root, b, destination):
    return (verify_success(root,b.identity,destination,SUITES) if kind == 'pass'
            else verify_failure(root,b.identity,destination))


def export_evidence(source, b, enrollment, kind, key):
    """Called by the trusted runner wrapper only after service exit and cleanup.
    Replays/copies bounded retained evidence; never exports the source or scratch tree.
    """
    check_enrollment(b,enrollment)
    require(kind in KINDS, 'envelope kind')
    receipt, folder = KINDS[kind]
    source=Path(source)
    with directory(source) as fd:
        raw=read_at(fd,receipt,MIB)
    with tempfile.TemporaryDirectory(prefix='ink-export-') as tmp:
        verified=Path(tmp)/folder
        replay(kind,source,b,verified)
        with directory(source) as fd:
            require(read_at(fd,receipt,MIB)==raw,'receipt changed during export')
        output=io.BytesIO()
        with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_STORED,allowZip64=False) as archive:
            archive.writestr(receipt,raw)
            with directory(verified) as fd:
                for p in sorted(verified.rglob('*')):
                    if p.is_dir(): continue
                    rel=p.relative_to(verified).as_posix(); name=folder+'/'+rel
                    cap=limits(kind,name)
                    require(cap>0,'unexpected verified file')
                    archive.writestr(name,read_at(fd,rel,cap))
        payload=output.getvalue()
    return payload, tag(key,enrollment,kind,payload)


def unpack(payload, kind, destination):
    """No extractall, compression, paths outside allowlist, links, or duplicate entries."""
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        entries=archive.infolist()
        require(0 < len(entries) <= 270, 'archive inventory limit')
        names=set(); total=0
        for entry in entries:
            name=entry.filename; cap=limits(kind,name)
            mode=(entry.external_attr >> 16) & 0xffff
            require(entry.orig_filename==name and name not in names and cap>0 and
                    not entry.is_dir() and stat.S_IFMT(mode) in (0,stat.S_IFREG) and
                    entry.compress_type==zipfile.ZIP_STORED and not entry.flag_bits & 1 and
                    0 < entry.file_size <= cap and entry.compress_size==entry.file_size,'unsafe archive entry')
            names.add(name); total+=entry.file_size
            require(total<=MAX_ARTIFACTS+2*MIB,'archive expanded limit')
            with archive.open(entry) as stream:
                data=stream.read(cap+1)
            require(len(data)==entry.file_size,'archive entry size mismatch')
            p=destination/name
            p.parent.mkdir(mode=0o700,exist_ok=True)
            durable_file(p,data)


def intake(authority, b, enrollment, kind, key, payload, mac):
    """One shot per enrolled build, authenticated before parsing; no status writes.
    A crash after claiming intake leaves a blocked attempt for owner reconciliation.
    """
    check_enrollment(b,enrollment)
    run, current=authority.enrollment(b)
    require(current==enrollment,'enrollment changed')
    require(sha256(mac) and hmac.compare_digest(mac,tag(key,enrollment,kind,payload)), 'envelope authentication failed')
    record=authority.record(b)
    require(record['building'] or record['result']==('SUCCESS' if kind=='pass' else 'FAILURE'), 'incompatible build result')
    require(not any((run/n).exists() or (run/n).is_symlink() for n in ('retained','intake.json')), 'intake already exists')
    # Atomic claim; never retry implicitly after an interrupted authenticated import.
    (run/'intake-claimed').mkdir(mode=0o700,exist_ok=False)
    sync_directory(run)
    receipt, folder=KINDS[kind]
    with tempfile.TemporaryDirectory(prefix='intake-',dir=run) as tmp:
        incoming=Path(tmp)/'incoming'; incoming.mkdir(mode=0o700)
        unpack(payload,kind,incoming)
        require(set(p.name for p in incoming.iterdir())=={receipt,folder},'unexpected envelope root')
        result=replay(kind,incoming,b,Path(tmp)/'verified')
        with directory(incoming) as fd:
            receipt_hash=digest(read_at(fd,receipt,MIB))
        require(authority.enrollment(b)[1]==enrollment,'enrollment changed during intake')
        now=authority.record(b)
        require(now['building'] or now['result']==('SUCCESS' if kind=='pass' else 'FAILURE'),'build changed during intake')
        # Private root and exclusive claim are the concurrency boundary.
        os.rename(incoming,run/'retained'); sync_directory(run)
        data=dict(enrollment=enrollment,kind=kind,receipt_sha256=receipt_hash,
                  manifest_sha256=result['manifest_sha256'])
        durable_file(run/'intake.json',encoded(data))
    return data
