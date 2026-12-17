"""Trusted agent-side runner/export adapter, not an installed job or CLI.

The caller authenticates the enrollment/runtime and supplies only private,
controller-selected paths and a reviewed, pinned deployment. The sandbox has
no key; the caller delivers it separately only after run_candidate returns.
This code is not an isolation boundary against a compromised agent UID.
"""
from dataclasses import dataclass
from pathlib import Path
import re

from evidence_intake import check_enrollment
from evidence_transport import stage_evidence
from execution_evidence import json_at, check_receipt
from mr_contract import Identity, require, strict_json, validate_metadata
from ordinary_runner import VerifiedJvmFailure, config_load, execute
from status_coordinator import private


@dataclass(frozen=True)
class Retained:
    binding: object
    enrollment_bytes: bytes
    root: Path
    output_root: Path
    kind: str


def canonical_private(path, directory=False):
    p=Path(path)
    require(p.is_absolute() and p.resolve(strict=True)==p, 'bridge private path')
    private(p,directory)
    return p


def check_run(root, output):
    root=canonical_private(root,True)
    require(root.parent==output and re.fullmatch(r'ordinary\.[A-Za-z0-9_-]+',root.name), 'unexpected runner output')
    return root


def run_candidate(binding, enrollment, identity_file, metadata_file, config_file):
    """Run the existing trusted isolation wrapper without any evidence key."""
    from status_coordinator import encoded
    check_enrollment(binding,enrollment)
    expected=encoded(enrollment)
    identity_file,metadata_file,config_file=(canonical_private(x) for x in (identity_file,metadata_file,config_file))
    require(Identity.parse(strict_json(identity_file))==binding.identity,'runner identity mismatch')
    require(validate_metadata(binding.identity,strict_json(metadata_file))==binding.ref,'runner metadata mismatch')
    output=canonical_private(config_load(config_file)['output_root'],True)
    runs=[]
    def selected(path):
        require(not runs,'multiple runner outputs')
        runs.append(check_run(path,output))
    try:
        result=execute(identity_file,metadata_file,config_file,on_run=selected)
    except VerifiedJvmFailure:
        kind='android_jvm'
    else:
        check_receipt(result,binding.identity,success=True)
        kind='pass'
    require(len(runs)==1 and encoded(enrollment)==expected,'runner output or enrollment changed')
    root=check_run(runs[0],output)
    receipt='receipt.json' if kind=='pass' else 'failure-receipt.json'
    check_receipt(json_at(root,receipt),binding.identity,success=kind=='pass')
    return Retained(binding,expected,root,output,kind)


def stage_retained(record,binding,enrollment,key,destination):
    """One exclusive staging path; reuse existing replay, HMAC and block export."""
    from status_coordinator import encoded
    check_enrollment(binding,enrollment)
    require(isinstance(record,Retained) and record.binding==binding and
            record.enrollment_bytes==encoded(enrollment),'retained attempt mismatch')
    require(type(key) is bytes and len(key)==32,'ephemeral key required')
    output=canonical_private(record.output_root,True)
    root=check_run(record.root,output)
    return stage_evidence(destination,root,binding,enrollment,record.kind,key)
