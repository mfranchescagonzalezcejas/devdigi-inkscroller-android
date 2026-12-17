"""Bounded runner evidence and controller-side replay; never status authority by itself."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re

from mr_contract import (MIB, TEST, collect, read_at, require, verify_junit)

MAX_FAILURE = 64*MIB
TASKS = ('checkDevDebugAarMetadata','testDevDebugUnitTest','lintDevDebug',
         'assembleDevDebug','assembleDevDebugAndroidTest')
PILOT_SUITES = (9,19,8)
# The next integrated worker includes this module's test suite; caller pins the count.


def digest(data):
    return hashlib.sha256(data).hexdigest()


@contextmanager
def directory(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        yield fd
    finally:
        os.close(fd)


def json_at(root, name):
    # Use the same duplicate-key policy as other trusted metadata.
    from status_contract import unique
    with directory(root) as fd:
        return json.loads(read_at(fd,name,MIB).decode('utf-8'),object_pairs_hook=unique)


def manifest(files):
    return ''.join(f'{digest(data)}  {name}\n' for name,data in sorted(files.items())).encode()


def write_files(destination, files):
    destination.mkdir(mode=0o700,parents=False,exist_ok=False)
    for name,data in sorted(files.items()):
        target = destination/name
        target.parent.mkdir(mode=0o700,exist_ok=True)
        with target.open('xb') as f:
            f.write(data)
        target.chmod(0o600)
    result=manifest(files)
    with (destination/'SHA256SUMS').open('xb') as f:
        f.write(result)
    (destination/'SHA256SUMS').chmod(0o600)
    return digest(result)


def failure_files(root, *, retained=False):
    """Only called after cleanup; no directory traversal through candidate links."""
    prefix='junit' if retained else 'scratch/project/app/build/test-results/testDevDebugUnitTest'
    with directory(root) as fd:
        child=os.dup(fd)
        try:
            for part in prefix.split('/'):
                next_fd=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=child)
                os.close(child); child=next_fd
            names=sorted(os.listdir(child))
            if not retained and 'binary' in names:
                # Gradle binary reports are not part of the proof and are never traversed.
                binary=os.open('binary',os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=child)
                os.close(binary); names.remove('binary')
        finally:
            os.close(child)
        require(0 < len(names) <= 256 and all(TEST.fullmatch(n) for n in names),'failed JUnit inventory')
        if retained:
            require(set(os.listdir(fd))=={'junit','service.log','SHA256SUMS'},'unexpected failure evidence')
        files={'service.log':read_at(fd,'service.log',16*MIB)}
        total=len(files['service.log'])
        for name in names:
            data=read_at(fd,prefix+'/'+name,min(2*MIB,MAX_FAILURE-total))
            total+=len(data); files['junit/'+name]=data
        if retained:
            require(read_at(fd,'SHA256SUMS',MIB)==manifest(files),'failure manifest changed')
    log=files['service.log'].decode('utf-8',errors='replace')
    require(re.search(r':app:testDevDebugUnitTest FAILED\b',log) and
            re.search(r'BUILD FAILED\b',log) and 'OFFLINE_MR_BUILD=PASS' not in log,
            'no verified JVM task failure')
    return files


def replay_failure(source, destination, *, retained=False):
    files=failure_files(source,retained=retained)
    pin=write_files(destination,files)
    counts=verify_junit(destination/'junit',expect_failure=True)
    return {'jvm':counts,'manifest_sha256':pin,'artifact_bytes':sum(map(len,files.values())),
            'artifact_count':len(files)}


def capture_failure(run, identity, report, rc):
    """Runner calls only after real nonzero exit, service cleanup and input/cache checks."""
    require(type(rc) is int and rc>0,'nonzero service exit required')
    require(report.get('identity')==identity.__dict__,'failure candidate identity')
    result=replay_failure(run,run/'failure-artifacts')
    receipt=dict(identity=identity.__dict__,candidate=report,artifacts=result,
                 service_exit=rc,service_cleanup='PASS',cache_integrity='PASS',
                 result='DIAGNOSTIC_JVM_FAILURE',status_authorized=False,merge_authorized=False)
    with (run/'failure-receipt.json').open('x') as f:
        json.dump(receipt,f,sort_keys=True,indent=2); f.write('\n')
    return receipt


def check_receipt(receipt, identity, *, success):
    expected={'identity','candidate','artifacts','service_exit','service_cleanup',
              'cache_integrity','result','status_authorized','merge_authorized'}
    if success: expected.add('scratch_cleanup')
    require(isinstance(receipt,dict) and set(receipt)==expected,'receipt schema')
    require(receipt['identity']==identity.__dict__ and isinstance(receipt['candidate'],dict) and
            receipt['candidate'].get('identity')==identity.__dict__,'receipt identity')
    require(receipt['status_authorized'] is False and receipt['merge_authorized'] is False and
            receipt['service_cleanup']==receipt['cache_integrity']=='PASS','receipt boundary')
    rc=receipt['service_exit']
    require(type(rc) is int and (rc==0 if success else rc>0),'receipt exit')
    require(receipt['result']==('DIAGNOSTIC_PASS' if success else 'DIAGNOSTIC_JVM_FAILURE'), 'receipt result')
    if success: require(receipt['scratch_cleanup']=='PASS','scratch not cleaned')


def suite_counts(log):
    runs=re.findall(r'(?m)^Ran (\d+) tests? in [^\n]+\n(?:\s*\n)*OK\s*$',log)
    # The worker logs contain unittest verbose output and one final OK per suite.
    require(len(runs)==len(re.findall(r'(?m)^Ran \d+ tests? in ',log)),'Python suite did not pass')
    return tuple(map(int,runs))


def verify_success(run, identity, destination, suites):
    receipt=json_at(run,'receipt.json'); check_receipt(receipt,identity,success=True)
    result=collect(run/'artifacts',destination,retained=True)
    require(result==receipt['artifacts'],'positive artifact receipt mismatch')
    gitleaks=(destination/'gitleaks.txt').read_text(errors='replace')
    require('no leaks found' in gitleaks.lower(),'Gitleaks report missing success')
    require(suite_counts((destination/'hook-tests.txt').read_text())==(11,) and
            suite_counts((destination/'validator-tests.txt').read_text())==suites,'Python suite mismatch')
    gradle=(destination/'gradle.txt').read_text(errors='replace')
    require('BUILD SUCCESSFUL' in gradle and 'BUILD FAILED' not in gradle and
            all(re.search(r'(?m)^> Task :app:'+task+r'(?:\s|$)',gradle) for task in TASKS),'Gradle task evidence')
    return result


def verify_failure(run, identity, destination):
    receipt=json_at(run,'failure-receipt.json'); check_receipt(receipt,identity,success=False)
    result=replay_failure(run/'failure-artifacts',destination,retained=True)
    require(result==receipt['artifacts'],'failure artifact receipt mismatch')
    return result
