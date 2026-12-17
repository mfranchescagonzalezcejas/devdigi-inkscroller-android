#!/usr/bin/env python3
"""Owner-operated offline MR pilot. Deploy from reviewed code outside candidate SCM.
No automatic authorization, GitLab status publication, release, or networked seeding.
"""
import argparse
from execution_evidence import capture_failure
from contextlib import ExitStack
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import signal
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import uuid
import xml.etree.ElementTree as ET
from mr_contract import (Identity, collect, prepare, require, strict_json,
                         Rejected, MIB)

HERE = Path(__file__).resolve().parent
MAX_LOG = 16*MIB
CONFIG_KEYS = {'sdk','jdk','gradle','cache','cache_manifest_sha256','locks','output_root'}


def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def real_path(value, directory=True):
    require(isinstance(value, str), 'path type')
    p = Path(value)
    require(p.is_absolute() and p.resolve(strict=True) == p and not p.is_symlink(), 'noncanonical path')
    require(p.is_dir() if directory else p.is_file(), 'wrong path kind')
    return p


def config_load(path):
    cfg = strict_json(path)
    require(isinstance(cfg, dict) and set(cfg) == CONFIG_KEYS, 'config schema')
    require(isinstance(cfg['cache_manifest_sha256'],str) and re.fullmatch('[a-f0-9]{64}',cfg['cache_manifest_sha256']), 'cache manifest digest')
    require(isinstance(cfg['locks'],list) and 0 < len(cfg['locks']) <= 16, 'shared lock list')
    require(all(isinstance(x,str) for x in cfg['locks']) and len(set(cfg['locks'])) == len(cfg['locks']), 'duplicate/invalid locks')
    for key in ('sdk','jdk','gradle','cache','output_root'):
        cfg[key] = real_path(cfg[key])
    cfg['locks'] = [real_path(x,False) for x in sorted(cfg['locks'])]
    for key in ('cache','output_root'):
        st=cfg[key].stat()
        require(st.st_uid == os.getuid() and stat.S_IMODE(st.st_mode)&0o077 == 0, 'private path required')
    require((cfg['sdk']/'platforms/android-37.0/android.jar').is_file(), 'SDK 37 unavailable')
    require(os.access(cfg['jdk']/'bin/java',os.X_OK) and os.access(cfg['gradle']/'bin/gradle',os.X_OK), 'toolchain unavailable')
    return cfg


def verify_cache(cache, pinned):
    manifest=cache/'SHA256SUMS'
    require(manifest.is_file() and not manifest.is_symlink() and manifest.stat().st_size <= 8*MIB, 'cache manifest')
    require(digest(manifest)==pinned, 'cache manifest identity changed')
    expected={}
    for line in manifest.read_text().splitlines():
        match=re.fullmatch(r'([a-f0-9]{64})  (.+)',line)
        require(match is not None, 'cache manifest format')
        h,name=match.groups(); p=Path(name)
        require(not p.is_absolute() and '..' not in p.parts and name not in expected and
                (name=='identity.txt' or name.startswith('modules-2/')), 'cache manifest path')
        expected[name]=h
    require('identity.txt' in expected and any(n.startswith('modules-2/') for n in expected), 'cache inventory empty')
    require(set(p.name for p in cache.iterdir())=={'modules-2','identity.txt','SHA256SUMS'}, 'cache root inventory')
    require((cache/'modules-2').is_dir() and not (cache/'modules-2').is_symlink(), 'cache modules root')
    actual={}
    for p in [cache/'identity.txt',*(cache/'modules-2').rglob('*')]:
        require(not p.is_symlink() and (p.is_dir() or p.is_file()), 'unsafe cache entry')
        if p.is_file(): actual[p.relative_to(cache).as_posix()]=digest(p)
    require(actual==expected, 'cache content changed')


def lock_all(stack, paths):
    for p in paths:
        fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
        f=stack.enter_context(os.fdopen(fd,'rb'))
        st=os.fstat(f.fileno())
        require(stat.S_ISREG(st.st_mode) and st.st_uid==os.getuid() and st.st_nlink==1, 'unsafe shared lock')
        fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)


def enough_ram():
    line=next(l for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:'))
    require(int(line.split()[1])>=7340032, 'available RAM below 7 GiB')


def run_bounded(command, log, timeout=1230, limit=MAX_LOG):
    """Log bounded output without streaming candidate text into Jenkins console."""
    deadline=time.monotonic()+timeout
    proc=subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, start_new_session=True)
    written=0
    try:
        with log.open('xb') as f, selectors.DefaultSelector() as selector:
            selector.register(proc.stdout,selectors.EVENT_READ)
            while selector.get_map():
                remaining=deadline-time.monotonic()
                if remaining<=0: raise subprocess.TimeoutExpired(command,timeout)
                for key,_ in selector.select(min(remaining,.2)):
                    block=os.read(key.fd,65536)
                    if not block: selector.unregister(key.fileobj); continue
                    written+=len(block)
                    require(written<=limit,'service output limit exceeded')
                    f.write(block)
        return proc.wait(timeout=max(0.01,deadline-time.monotonic()))
    finally:
        if proc.poll() is None: proc.kill(); proc.wait()
        proc.stdout.close()


def service_cleanup(unit):
    subprocess.run(['/usr/bin/systemctl','--user','stop',unit],stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=25,check=False)
    r=subprocess.run(['/usr/bin/systemctl','--user','is-active',unit],stdin=subprocess.DEVNULL,
                     capture_output=True,text=True,timeout=10,check=False)
    require(r.returncode in (3,4) and r.stdout.strip() in ('inactive','failed','unknown'),
            'service cleanup unconfirmed')


class VerifiedJvmFailure(Rejected):
    """The runner captured bounded JVM failure evidence after cleanup."""


def execute(approval, metadata, config, *, on_run=None):
    identity=Identity.parse(strict_json(approval))
    mr=strict_json(metadata)
    cfg=config_load(config)
    with ExitStack() as stack:
        lock_all(stack,cfg['locks'])
        enough_ram()
        verify_cache(cfg['cache'],cfg['cache_manifest_sha256'])
        run=Path(tempfile.mkdtemp(prefix='ordinary.',dir=cfg['output_root']))
        if on_run is not None: on_run(run)
        print('PILOT_EVIDENCE_DIR='+str(run),flush=True)
        report=prepare(identity,mr,run/'candidate')
        inp=run/'input'; inp.mkdir(mode=0o700)
        for source,name in ((run/'candidate/source.bundle','source.bundle'),(HERE/'ordinary-worker.sh','ordinary-worker.sh')):
            require(source.is_file() and not source.is_symlink(),'trusted input unavailable')
            shutil.copyfile(source,inp/name); (inp/name).chmod(0o400)
        inp.chmod(0o500)
        expected={p.name:digest(p) for p in inp.iterdir()}
        require(expected['source.bundle']==report['bundle_sha256'],'bundle identity')
        work=run/'scratch'; work.mkdir(mode=0o700)
        unit='devdigi-inkscroller-mr-'+uuid.uuid4().hex+'.service'
        env={'PATH':'/usr/bin','LC_ALL':'C','SDK':str(cfg['sdk']),'JDK':str(cfg['jdk']),
             'GRADLE':str(cfg['gradle']),'CACHE':str(cfg['cache']),'INPUT':str(inp),'WORK':str(work),
             'SOURCE':identity.source,'TARGET':identity.target,'TREE':identity.tree,'MODE':'offline'}
        properties=('MemoryAccounting=yes','TasksAccounting=yes','MemoryHigh=5G','MemoryMax=6G',
                    'MemorySwapMax=0','CPUQuota=300%','TasksMax=512','RuntimeMaxSec=20min',
                    'TimeoutStopSec=15s','KillMode=control-group','Delegate=no','LimitCORE=0')
        command=['/usr/bin/systemd-run','--user','--wait','--pipe','--collect','--service-type=exec','--unit='+unit,
                 *['--property='+p for p in properties],'/usr/bin/env','-i',
                 *[k+'='+v for k,v in env.items()],'/usr/bin/bash','--noprofile','--norc',str(HERE/'ordinary-launcher.sh')]
        enough_ram()
        try:
            rc=run_bounded(command,run/'service.log')
        finally:
            service_cleanup(unit)
        # Never traverse or read candidate scratch before cleanup is confirmed.
        require(set(p.name for p in inp.iterdir())==set(expected) and all(not p.is_symlink() and digest(p)==expected[p.name] for p in inp.iterdir()), 'input changed')
        verify_cache(cfg['cache'],cfg['cache_manifest_sha256'])
        if rc != 0:
            # Unclassified failures stay operational; never manufacture a candidate receipt.
            try:
                capture_failure(run,identity,report,rc)
            except (OSError,ValueError,ET.ParseError):
                raise Rejected('offline service failed: '+str(rc)+'; no verified JVM evidence') from None
            raise VerifiedJvmFailure('offline JVM validation failed; bounded diagnostic receipt retained')
        require(b'OFFLINE_MR_BUILD=PASS' in (run/'service.log').read_bytes().splitlines(),'worker terminal marker missing')
        result=collect(work/'evidence',run/'artifacts')
        receipt={'identity':identity.__dict__,'candidate':report,'artifacts':result,'service_exit':rc,
                 'service_cleanup':'PASS','cache_integrity':'PASS','result':'DIAGNOSTIC_PASS',
                 'merge_authorized':False,'status_authorized':False}
        require(shutil.rmtree.avoids_symlink_attacks,'safe scratch removal unavailable')
        shutil.rmtree(work)
        require(not work.exists() and not work.is_symlink(),'scratch cleanup unconfirmed')
        receipt['scratch_cleanup']='PASS'
        (run/'receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
        return receipt


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--approval',type=Path,required=True,help='trusted controller identity input, outside SCM (manual pilot: owner approval)')
    p.add_argument('--metadata',type=Path,required=True,help='fresh same-project GitLab MR metadata from trusted caller')
    p.add_argument('--config',type=Path,required=True,help='owner-managed host configuration, outside SCM')
    a=p.parse_args()
    print(json.dumps(execute(a.approval,a.metadata,a.config),sort_keys=True))


if __name__=='__main__':
    os.umask(0o077)
    def interrupted(signum, frame):
        raise KeyboardInterrupt
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, interrupted)
    try:
        main()
    except KeyboardInterrupt:
        sys.exit('STOP: interrupted; transient service cleanup attempted')
    except (OSError,ValueError,subprocess.SubprocessError) as exc:
        sys.exit('STOP: '+str(exc))
