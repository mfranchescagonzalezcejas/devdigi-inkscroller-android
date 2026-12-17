"""Trusted agent CLI, called only by a pinned controller inline definition."""
import argparse
import base64
import os
from pathlib import Path
import signal

from agent_bridge import Retained, canonical_private, run_candidate, stage_retained
from evidence_intake import check_enrollment, durable_file
from mr_contract import require, strict_json, validate_metadata
from ordinary_runner import config_load, digest
from status_coordinator import encoded, restore_binding


def dispatch(root):
    root=canonical_private(root,True)
    d=strict_json(canonical_private(root/'dispatch.json'))
    require(isinstance(d,dict) and set(d)=={'binding','enrollment','metadata'},'dispatch schema')
    b=restore_binding(d['binding']); e=d['enrollment']; check_enrollment(b,e)
    require(root.name==f'MR-{b.identity.iid}-{b.build_number}' and b.publisher_id==45689356,'agent dispatch identity')
    require(validate_metadata(b.identity,d['metadata'])==b.ref,'agent metadata mismatch')
    return b,e,d['metadata']


def run(root,config):
    b,e,mr=dispatch(root)
    require(not (root/'key.b64').exists() and not (root/'key.b64').is_symlink(),'key present before runner')
    durable_file(root/'identity.json',encoded(b.identity.__dict__))
    durable_file(root/'metadata.json',encoded(mr))
    record=run_candidate(b,e,root/'identity.json',root/'metadata.json',config)
    durable_file(root/'retained.json',encoded({'binding':b.exact(),'enrollment':e,'kind':record.kind,
                                             'root':str(record.root),'output_root':str(record.output_root)}))
    durable_file(root/'result-ready.json',encoded({'kind':record.kind}))


def stage(root,config):
    b,e,_=dispatch(root)
    data=strict_json(canonical_private(root/'retained.json'))
    require(isinstance(data,dict) and set(data)=={'binding','enrollment','kind','root','output_root'} and
            data['binding']==b.exact() and data['enrollment']==e and
            Path(data['output_root'])==config_load(config)['output_root'],'retained binding')
    record=Retained(b,encoded(e),Path(data['root']),Path(data['output_root']),data['kind'])
    p=canonical_private(root/'key.b64')
    require(p.stat().st_size==44,'key length')
    try:
        raw=p.read_bytes(); key=base64.b64decode(raw,validate=True)
        require(len(key)==32 and base64.b64encode(key)==raw,'key encoding')
    finally: p.unlink()
    try: stage_retained(record,b,e,key,root/'stage')
    finally: key=None; raw=None


def main():
    a=argparse.ArgumentParser(); a.add_argument('phase',choices=('run','stage')); a.add_argument('--root',type=Path,required=True)
    a.add_argument('--config',type=Path,required=True); a.add_argument('--config-pin',required=True); a.add_argument('--deployment-pin',required=True); args=a.parse_args()
    root=canonical_private(args.root,True); config=canonical_private(args.config)
    require(digest(config)==args.config_pin,'agent config pin changed')
    b,e,_=dispatch(root); require(e['deployment_sha256']==args.deployment_pin,'agent deployment identity')
    {'run':run,'stage':stage}[args.phase](root,config)


if __name__=='__main__':
    os.umask(0o077)
    def interrupted(*_): raise KeyboardInterrupt
    for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP): signal.signal(sig,interrupted)
    try: main()
    except (Exception,KeyboardInterrupt): raise SystemExit('TRUSTED_AGENT_BLOCKED; no successful evidence asserted')
