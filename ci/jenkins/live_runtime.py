"""Trusted host dispatcher/observer for InkScroller. Never import from candidate SCM.

Controller spool is private to Jenkins; host Docker access is trusted (root-equivalent).
No service installation or job activation occurs by importing this module.
"""
import argparse
import ast
import base64
import hashlib
import ipaddress
import json
import os
from pathlib import Path, PurePosixPath
import re
import secrets
import signal
import shutil
import stat
import subprocess
import tempfile
import time
import urllib.parse
import urllib.request

from attempt_orchestration import RuntimeSelection, bind_discovered
from controller_authority import ControllerAuthority, JenkinsReader, sha256
from evidence_intake import KINDS, MAX_ENVELOPE, durable_file, enroll, sync_directory
from evidence_transport import PLAN_LIMIT, receive_evidence
from mr_contract import PROJECT, REPO, MIB, git, require, strict_json
from status_contract import BUILD_ROOT, JOB_ROOT, OWNER, NoRedirect, StatusReader, StatusTransport, active, positive, unique
from status_coordinator import Coordinator, Journal, encoded, private, restore_binding
from retry_authorization import RetryAuthorizationStore

RUN = re.compile(r'MR-([1-9][0-9]{0,8})-([1-9][0-9]{0,8})\Z')
HOST = Path.home()/'.devdigi-inkscroller-ci'
SPOOL = '/var/jenkins_home/inkscroller-runtime-v2'
MIN_FREE = 2*1024**3
PUBLISHER = 45689356
DISCOVERY = 45689353
JENKINS_VERSION = '2.580.3'
READER = 'inkscroller-ci-build-reader'
FILES = {'request.json':MIB, 'dispatch.json':MIB, 'result-ready.json':4096,
         'key.b64':44, 'received/plan.json':PLAN_LIMIT, 'received/envelope.zip':MAX_ENVELOPE,
         'intake.ok':4096, 'blocked':4096}


def name_for(b): return f'MR-{b.identity.iid}-{b.build_number}'


def decode(raw): return json.loads(raw.decode('utf-8'),object_pairs_hook=unique)


def secure_path(path, directory=False):
    p=Path(path); require(p.is_absolute() and p.resolve(strict=True)==p,'noncanonical private path')
    private(p,directory); return p


def verify_retained_manifest_paths(root, raw):
    try:
        lines=raw.decode('ascii').splitlines()
    except UnicodeDecodeError:
        require(False,'retained manifest encoding')
    require(bool(lines),'retained manifest empty')
    seen=set()
    for line in lines:
        match=re.fullmatch(r'([a-f0-9]{64})  (.+)',line)
        require(match is not None,'retained manifest format')
        name=match.group(2)
        require('\\' not in name and
                all(ord(char)>=0x20 and ord(char)!=0x7f for char in name),
                'retained manifest path')
        relative=PurePosixPath(name)
        require(not relative.is_absolute() and relative.parts and
                '..' not in relative.parts,'retained manifest path')
        normalized=relative.as_posix()
        require(normalized not in seen,'retained manifest duplicate path')
        seen.add(normalized)
        target=root.joinpath(*relative.parts)
        require(target.exists(),'retained manifest file missing')
        secure_path(target)


def load_historical_enrollment_pins(deployment_root,current_pin,*,include_suites=False):
    """Load only explicitly manifest-pinned history from retained deployments."""
    require(isinstance(current_pin,str) and re.fullmatch(r'[a-f0-9]{64}',current_pin),
            'current deployment pin')
    root=secure_path(deployment_root,True)
    manifest=secure_path(root/'SHA256SUMS')
    raw=manifest.read_bytes()
    require(len(raw)<=8*MIB and hashlib.sha256(raw).hexdigest()==current_pin,
            'deployment manifest pin')
    registry=root/'enrollment-pins.json'
    entries=[line for line in raw.decode('ascii').splitlines()
             if line.endswith('  enrollment-pins.json')]
    if not registry.exists() and not registry.is_symlink():
        require(not entries,'history registry manifest entry missing')
        return (frozenset(),{}) if include_suites else frozenset()
    secure_path(registry)
    registry_bytes=registry.read_bytes()
    expected=f'{hashlib.sha256(registry_bytes).hexdigest()}  enrollment-pins.json'
    require(entries==[expected],'history registry not manifest-pinned')
    data=strict_json(registry)
    require(isinstance(data,dict) and set(data)=={'schema','historical_deployment_sha256s'} and
            data['schema']==1,'history registry schema')
    pins=data['historical_deployment_sha256s']
    require(isinstance(pins,list) and len(pins)<=128 and pins==sorted(pins) and
            len(set(pins))==len(pins) and current_pin not in pins and
            all(isinstance(pin,str) and re.fullmatch(r'[a-f0-9]{64}',pin) for pin in pins),
            'history registry pins')
    if not pins:
        return (frozenset(),{}) if include_suites else ()

    store=secure_path(root.parent,True)
    children=sorted(store.iterdir(),key=lambda path:path.name)
    require(len(children)<=256,'deployment history inventory limit')
    available=set(); suite_counts={}
    for candidate in children:
        if candidate==root or candidate.is_symlink() or not candidate.is_dir():
            continue
        candidate_manifest=candidate/'SHA256SUMS'
        if not candidate_manifest.exists() or candidate_manifest.is_symlink():
            continue
        info=candidate_manifest.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1:
            continue
        pin=hashlib.sha256(candidate_manifest.read_bytes()).hexdigest()
        if pin not in pins:
            continue
        secure_path(candidate,True); secure_path(candidate_manifest)
        verify_retained_manifest_paths(candidate,candidate_manifest.read_bytes())
        result=subprocess.run(['sha256sum','--check','--strict','SHA256SUMS'],cwd=candidate,
                              stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL,timeout=60,check=False)
        require(result.returncode==0,'historical deployment manifest invalid')
        available.add(pin)
        if include_suites:
            manifest_names={line.split('  ',1)[1] for line in
                            candidate_manifest.read_text(encoding='ascii').splitlines()}
            relative='ci/jenkins/controller_authority.py'
            require(relative in manifest_names,'historical suite source not manifest-pinned')
            suite_counts[pin]=historical_suite_tuple(secure_path(candidate/relative))
    require(available==set(pins),'historical deployment manifest unavailable')
    require(not include_suites or set(suite_counts)==set(pins),
            'historical suite contract inventory')
    return (frozenset(pins),suite_counts) if include_suites else frozenset(pins)


def historical_suite_tuple(source):
    """Read a literal suite contract without executing historical Python code."""
    try:
        tree=ast.parse(source.read_text(encoding='utf-8'),filename=str(source))
    except (OSError,UnicodeError,SyntaxError) as exc:
        raise ValueError('historical suite contract unavailable') from exc
    values=[]
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(
                isinstance(target,ast.Name) and target.id=='SUITES'
                for target in node.targets):
            values.append(node.value)
        elif isinstance(node,ast.AnnAssign) and isinstance(node.target,ast.Name) and node.target.id=='SUITES':
            values.append(node.value)
    require(len(values)==1,'historical suite contract shape')
    try:
        counts=ast.literal_eval(values[0])
    except (ValueError,TypeError) as exc:
        raise ValueError('historical suite contract literal') from exc
    require(isinstance(counts,tuple) and len(counts)==11 and
            all(type(count) is int and count>0 for count in counts),
            'historical suite contract counts')
    return counts


def request_identity(name, data):
    m=RUN.fullmatch(name)
    require(m is not None and isinstance(data,dict) and set(data)=={'iid','build','job','url','queue_id','timestamp','agent','selected_source','selected_target'},'request schema')
    iid,build=map(int,m.groups())
    require(type(data['iid']) is int and data['iid']==iid and type(data['build']) is int and data['build']==build
            and data['job']==f'{JOB_ROOT}/MR-{iid}' and data['url']==f'{BUILD_ROOT}MR-{iid}/{build}/'
            and data['agent']=='victus-android' and positive(data['queue_id']) and positive(data['timestamp']),'request identity')
    require(all(isinstance(data[k],str) and re.fullmatch('[a-f0-9]{40}',data[k]) and data[k]!='0'*40
                for k in ('selected_source','selected_target')) and data['selected_source']!=data['selected_target'],'build-start revision identity')
    return RuntimeSelection(data['job'],build,data['agent'],data['url'])


def match_selected(request, source, target):
    require(request['selected_source']==source and request['selected_target']==target,'build-start SCM revision is stale')


def trusted_build(reader,b,request):
    d=reader.build(b)
    require(all(type(d.get(k)) is type(v) and d[k]==v for k,v in {'number':b.build_number,'url':b.url,'queueId':request['queue_id'],'timestamp':request['timestamp'],'building':True}.items())
            and d.get('result') is None,'unconfirmed running Jenkins build')


def discover(reader, discovery, build_reader, name, request, root):
    selection=request_identity(name,request); iid=request['iid']; project=f'/projects/{PROJECT}'
    require(discovery.current_user().get('id')==DISCOVERY and reader.current_user().get('id')==PUBLISHER,'GitLab identity mismatch')
    mr=discovery._get(f'{project}/merge_requests/{iid}')
    require(mr.get('iid')==iid and mr.get('state')=='opened' and mr.get('draft') is False
            and mr.get('author',{}).get('id')==OWNER and mr.get('source_project_id')==PROJECT
            and mr.get('target_project_id')==PROJECT and mr.get('target_branch')=='develop','MR ineligible')
    source=discovery._get(f'{project}/repository/branches/'+urllib.parse.quote(mr['source_branch'],safe=''))['commit']['id']
    target=discovery._get(f'{project}/repository/branches/develop')['commit']['id']
    match_selected(request,source,target)
    require(mr.get('source_branch') not in ('test/275-wu17e-real-acceptance','test/275-wu17e-real-acceptance-r1','test/275-ci-status-api-probe-r1'),'historical acceptance branch')
    with tempfile.TemporaryDirectory(prefix='discover-',dir=root) as tmp:
        git(tmp,'init','--bare','--initial-branch=target')
        git(tmp,'fetch','--no-tags','--no-recurse-submodules',REPO,
            f'refs/merge-requests/{iid}/head:refs/heads/candidate','refs/heads/develop:refs/heads/target')
        b,_=bind_discovered(tmp,mr,source,target,selection,PUBLISHER)
    trusted_build(build_reader,b,request)
    # The publisher snapshot is independently checked by Coordinator.start.
    return b,mr


class DockerSpool:
    """Fixed container/path, no user-supplied shell fragments, bounded binary reads."""
    PREFIX='set -eu; umask 077; r="$1"; shift; [ -d "$r" ] && [ ! -L "$r" ] && [ "$(readlink -f "$r")" = "$r" ] && [ "$(stat -c "%a:%u" "$r")" = "700:$(id -u)" ] || exit 5; '
    DIR='d="$r/$1"; shift; [ -d "$d" ] && [ ! -L "$d" ] && [ "$(readlink -f "$d")" = "$d" ] && [ "$(stat -c "%a:%u" "$d")" = "700:$(id -u)" ] || exit 5; '
    CHECK='f="$d/$1"; shift; [ -e "$f" ] || { [ ! -L "$f" ] && exit 4; exit 5; }; [ -f "$f" ] && [ ! -L "$f" ] && [ "$(readlink -f "$f")" = "$f" ] && [ "$(stat -c "%a:%u:%h" "$f")" = "600:$(id -u):1" ] || exit 5; '
    def __init__(self,cid):
        require(isinstance(cid,str) and re.fullmatch('[a-f0-9]{64}',cid),'container identity'); self.cid=cid
    def call(self,script,*args,data=None,missing=False,cap=MIB):
        proc=subprocess.run(['/usr/bin/docker','exec','-i','--user','jenkins',self.cid,'/bin/sh','-c',self.PREFIX+script,'ink-spool',SPOOL,*args],input=data,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=150)
        if missing and proc.returncode==4: return None
        require(proc.returncode==0 and len(proc.stdout)<=cap,'controller spool unavailable or unsafe'); return proc.stdout
    def names(self):
        data=self.call('find "$r" -mindepth 1 -maxdepth 1 -type d -printf "%f\\n"',cap=16384)
        names=data.decode('ascii').splitlines(); require(len(names)<=128 and all(RUN.fullmatch(n) for n in names),'spool directory inventory'); return sorted(names)
    def read(self,name,field):
        require(RUN.fullmatch(name) and field in FILES,'spool path')
        if field.startswith('received/'):
            # Missing received directory is normal before publication.
            q='[ -d "$d/received" ] || { [ ! -L "$d/received" ] && exit 4; exit 5; }; [ ! -L "$d/received" ] && [ "$(stat -c "%a:%u" "$d/received")" = "700:$(id -u)" ] || exit 5; '
        else: q=''
        cap=FILES[field]; return self.call(self.DIR+q+self.CHECK+'head -c "$1" "$f"',name,field,str(cap+1),missing=True,cap=cap)
    def write(self,name,field,data):
        require(RUN.fullmatch(name) and field in {'dispatch.json','key.b64','intake.ok','blocked'} and type(data) is bytes and 0<len(data)<=FILES[field],'spool write path/size')
        self.call(self.DIR+'f="$d/$1"; t=$(mktemp "$d/.host.XXXXXXXX"); trap \'rm -f -- "$t"\' EXIT; cat > "$t"; chmod 600 "$t"; [ ! -e "$f" ] && [ ! -L "$f" ] || exit 5; sync -f "$t"; mv -T -- "$t" "$f"',name,field,data=data,cap=0)
    def archive_exists(self,name):
        require(RUN.fullmatch(name),'archive name')
        raw=self.call('a="$r-archive"; [ -d "$a" ] && [ ! -L "$a" ] && [ "$(readlink -f "$a")" = "$a" ] && [ "$(stat -c "%a:%u" "$a")" = "700:$(id -u)" ] || exit 5; if [ -e "$a/$1" ] || [ -L "$a/$1" ]; then printf yes; else printf no; fi',name,cap=3)
        require(raw in (b'yes',b'no'),'archive inventory'); return raw==b'yes'
    def archive(self,name):
        require(RUN.fullmatch(name),'archive name')
        require(not self.archive_exists(name),'archived attempt name reused')
        self.call(self.DIR+'a="$r-archive"; [ -d "$a" ] && [ ! -L "$a" ] && [ "$(readlink -f "$a")" = "$a" ] && [ "$(stat -c "%a:%u" "$a")" = "700:$(id -u)" ] && [ "$(stat -c %d "$a")" = "$(stat -c %d "$d")" ] && [ ! -e "$a/$(basename "$d")" ] && [ ! -L "$a/$(basename "$d")" ] && [ ! -e "$d/key.b64" ] && [ ! -L "$d/key.b64" ] || exit 5; mv -T -- "$d" "$a/$(basename "$d")"; sync -f "$a"',name,cap=0)
    def free_bytes(self):
        raw=self.call('df -Pk "$r"',cap=4096)
        rows=raw.decode('ascii').splitlines(); require(len(rows)==2,'controller disk inventory')
        fields=rows[1].split(); require(len(fields)==6 and fields[3].isdigit(),'controller disk observation'); return int(fields[3])*1024
    def retire_key(self,name):
        require(RUN.fullmatch(name),'spool name'); self.call(self.DIR+'f="$d/key.b64"; if [ -e "$f" ] || [ -L "$f" ]; then [ -f "$f" ] && [ ! -L "$f" ] && [ "$(stat -c "%a:%u:%h" "$f")" = "600:$(id -u):1" ] || exit 5; rm -- "$f"; fi',name,cap=0)


class Runtime:
    def __init__(self,root,spool,reader,discovery,publisher,build_reader,pin,select=discover,
                 accepted_deployments=(),historical_suites=()):
        self.root=secure_path(root,True); self.spool=spool; self.reader=reader; self.discovery=discovery; self.select=select
        self.authority=ControllerAuthority(self.root/'authority',build_reader,pin,
                                           accepted_deployments=accepted_deployments,
                                           historical_suites=historical_suites)
        self.journal=Journal(self.root/'journal'); self.coordinator=Coordinator(self.journal,reader,publisher,self.authority)
        self.retry_authorizations=RetryAuthorizationStore(self.root)
        self.claims=secure_path(self.root/'claims',True); self.keys={}
    def block(self,name):
        self.keys.pop(name,None); self.spool.retire_key(name)
        if self.spool.read(name,'blocked') is None: self.spool.write(name,'blocked',b'blocked; inspect trusted host journal\n')
    def dispatch(self,name):
        raw=self.spool.read(name,'request.json'); require(raw is not None,'missing request')
        req=decode(raw); request_identity(name,req)
        require(not self.spool.archive_exists(name),'archived attempt name reused')
        require(shutil.disk_usage(self.root).free>=MIN_FREE and self.spool.free_bytes()>=MIN_FREE,'runtime storage below reserve')
        claim=self.claims/name
        require(not claim.exists() and not claim.is_symlink(),'dispatch already claimed; no automatic replay')
        claim.mkdir(mode=0o700); sync_directory(self.claims)
        b,mr=self.select(self.reader,self.discovery,self.authority.reader,name,req,self.root)
        require(name_for(b)==name,'selected build mismatch')
        match_selected(req,b.identity.source,b.identity.target)
        with self.journal.lineage_locked(b.identity.project,b.identity.source,b.ref) as path:
            rows=self.journal.load(path,b)
        retry=bool(rows)
        if retry:
            # Only a host-private owner permit can select the existing retry path.
            # It is durably consumed before enrollment; Coordinator.start repeats
            # all journal, remote-history, identity and build-order checks.
            self.retry_authorizations.consume(b,rows[-1])
        e=enroll(self.authority.root,b,self.authority.reader,self.authority.deployment)
        require(e['queue_id']==req['queue_id'] and e['timestamp']==req['timestamp'],'enrollment request mismatch')
        if retry:
            self.coordinator.start(b,retry=True)
        else:
            self.coordinator.start(b)
        self.spool.write(name,'dispatch.json',encoded(dict(binding=b.exact(),enrollment=e,metadata=mr)))
        print(f'DISPATCH_RUNNING={name}',flush=True)
    def binding(self,name):
        path=secure_path(self.authority.root/name,True); e=strict_json(path/'enrollment.json'); b=restore_binding(e['binding'])
        require(name_for(b)==name and self.authority.enrollment(b)[1]==e,'attempt binding'); return b,e
    def running(self,b):
        with self.journal.locked(b) as path:
            row=self.coordinator.current(self.journal.load(path,b),b,'running')
            self.coordinator.authorized(b,row['pipeline_id'])
            statuses,pipelines,_,_=self.coordinator.remote(b)
            active(b,statuses,pipelines,row['job_id'],row['pipeline_id'])
            require(self.authority.record(b)['building'],'build ended before intake')
    def progress(self,name):
        if self.spool.read(name,'blocked') is not None or self.spool.read(name,'intake.ok') is not None: return
        if self.spool.read(name,'dispatch.json') is None:
            if self.spool.read(name,'request.json') is not None: self.dispatch(name)
            return
        b,e=self.binding(name)
        ready=self.spool.read(name,'result-ready.json')
        if ready is None: return
        d=decode(ready); require(isinstance(d,dict) and set(d)=={'kind'} and d['kind'] in KINDS,'result kind')
        kind=d['kind']
        claim=self.claims/name/'key-issued'
        if name not in self.keys:
            self.running(b)
            require(not claim.exists() and not claim.is_symlink(),'lost key; no reissue')
            require(self.spool.read(name,'key.b64') is None,'unexpected key file')
            durable_file(claim,b'issued\n'); key=secrets.token_bytes(32)
            self.keys[name]=(key,time.monotonic()+600,kind)
            self.spool.write(name,'key.b64',base64.b64encode(key)); return
        key,deadline,expected=self.keys[name]
        require(time.monotonic()<deadline and kind==expected,'key expired or result changed')
        plan=self.spool.read(name,'received/plan.json')
        if plan is None: return
        try:
            self.running(b)
            payload=self.spool.read(name,'received/envelope.zip'); require(payload is not None,'missing envelope')
            with tempfile.TemporaryDirectory(prefix='receive-',dir=self.root) as tmp:
                p=Path(tmp); durable_file(p/'plan.json',plan); durable_file(p/'envelope.zip',payload)
                receive_evidence(self.authority,b,e,kind,key,p)
            self.running(b)
            self.spool.write(name,'intake.ok',encoded({'kind':kind})); print(f'INTAKE_VERIFIED={name}:{kind}',flush=True)
        finally:
            self.keys.pop(name,None); self.spool.retire_key(name)
    def observe(self,name):
        run=secure_path(self.authority.root/name,True)
        marker=run/'observed-terminal'
        if marker.exists() or marker.is_symlink():
            secure_path(marker); return
        b,_=self.binding(name)
        record=self.authority.record(b)
        if record['building']: return
        self.keys.pop(name,None); self.spool.retire_key(name)
        with self.journal.locked(b) as path: rows=self.journal.load(path,b)
        if not rows: return
        current=rows[-1]; require(current['binding']==b.exact(),'attempt no longer current')
        if current['phase'] in ('start_intent','finish_intent'):
            current=self.coordinator.recover(b)  # GET only, never repeat uncertain POST
        if current['phase']=='running': current=self.coordinator.finish(b)
        require(current['phase']=='terminal','terminal state unconfirmed')
        durable_file(run/'observed-terminal',encoded(current)); print(f'COMPLETED_STATUS={name}:{current["plan"]["state"]}',flush=True)
    def retire_completed_spool(self,name):
        marker=self.authority.root/name/'observed-terminal'
        if not marker.exists() and not marker.is_symlink(): return
        row=strict_json(secure_path(marker)); b,_=self.binding(name)
        require(row['phase']=='terminal' and row['binding']==b.exact(),'terminal archive binding')
        with self.journal.locked(b) as path:
            require(row in self.journal.load(path,b),'terminal archive journal mismatch')
        require(not self.authority.record(b)['building'] and name not in self.keys,'attempt still active')
        require(self.spool.read(name,'key.b64') is None,'unretired key')
        self.spool.archive(name)
        print(f'TERMINAL_SPOOL_ARCHIVED={name}',flush=True)
    def tick(self):
        names=self.spool.names()
        for name in names:
            try:
                if (self.authority.root/name/'observed-terminal').exists(): continue
                self.progress(name)
            except Exception:
                self.block(name); print(f'DISPATCH_BLOCKED={name}',flush=True)
        for p in sorted(self.authority.root.iterdir()):
            require(RUN.fullmatch(p.name) and not p.is_symlink() and p.is_dir(),'authority inventory')
            try: self.observe(p.name)
            except Exception: print(f'OBSERVATION_BLOCKED={p.name}; no blind POST',flush=True)
        for name in names:
            try: self.retire_completed_spool(name)
            except Exception: print(f'ARCHIVE_BLOCKED={name}',flush=True)
    def close(self):
        for name in list(self.keys): self.block(name)


def docker(*args):
    p=subprocess.run(['/usr/bin/docker',*args],capture_output=True,timeout=10)
    require(p.returncode==0 and len(p.stdout)<=MIB,'Docker read unavailable'); return p.stdout.decode().strip()


def internal_reader(token):
    cid=docker('inspect','--format','{{.Id}}','jenkins'); require(re.fullmatch('[a-f0-9]{64}',cid),'container id')
    require(docker('inspect','--format','{{.State.Running}}',cid)=='true','Jenkins not running')
    networks=decode(docker('inspect','--format','{{json .NetworkSettings.Networks}}',cid).encode())
    op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    auth='Basic '+base64.b64encode((READER+':'+token).encode()).decode()
    for net in networks.values():
        try:
            nid=net['NetworkID']; require(re.fullmatch('[a-f0-9]{64}',nid),'network id')
            n=decode(docker('network','inspect','--format','{{json .}}',nid).encode())
            ip=ipaddress.IPv4Interface(n['Containers'][cid]['IPv4Address']).ip
            require(n['Driver']=='bridge' and str(ip)==net['IPAddress'] and ip.is_private and not (ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_unspecified),'unverified Docker bridge')
            base=f'http://{ip}:8080/'
            with op.open(base+'login',timeout=10) as r: require(r.status==200 and r.headers.get('X-Jenkins')==JENKINS_VERSION,'Jenkins endpoint mismatch')
            with op.open(urllib.request.Request(base+'whoAmI/api/json',headers={'Authorization':auth}),timeout=10) as r:
                d=decode(r.read(MIB+1)); require(r.headers.get('X-Jenkins')==JENKINS_VERSION and d.get('name')==READER and d.get('authenticated') is True,'reader identity mismatch')
            class InternalOpener:
                def open(self,request,timeout):
                    url=request.full_url; require(url.startswith(BUILD_ROOT) and re.fullmatch(r'MR-[1-9][0-9]*/[1-9][0-9]*/api/json\?tree=number,url,queueId,timestamp,building,result',url[len(BUILD_ROOT):]),'unexpected Jenkins read URL')
                    require(docker('inspect','--format','{{.Id}}','jenkins')==cid,'controller changed')
                    # Confirm the container still owns the exact bridge IP before sending the token.
                    current=decode(docker('network','inspect','--format','{{json .}}',nid).encode())
                    require(current['Driver']=='bridge' and ipaddress.IPv4Interface(current['Containers'][cid]['IPv4Address']).ip==ip,'controller route changed')
                    response=op.open(urllib.request.Request(base+url.removeprefix('https://jenkins.devdigi.dev/'),headers=dict(request.header_items())),timeout=timeout)
                    if response.headers.get('X-Jenkins')!=JENKINS_VERSION: response.close(); raise ValueError('Jenkins version changed')
                    return response
            return cid,JenkinsReader(READER,token,InternalOpener())
        except (OSError,ValueError,KeyError): continue
    raise ValueError('no verified Jenkins bridge')


def token(path):
    p=secure_path(path); v=p.read_text(); require(16<=len(v)<=1024 and '\n' not in v and '\r' not in v,'credential shape'); return v


def main():
    a=argparse.ArgumentParser(); a.add_argument('--root',type=Path,required=True); a.add_argument('--pin',required=True); args=a.parse_args()
    require(os.getuid()!=0 and sha256(args.pin),'host/pin mismatch')
    require(args.root==HOST/'runtime-v2','unexpected runtime root')
    manifest=Path(__file__).resolve().parents[2]/'SHA256SUMS'
    require(hashlib.sha256(manifest.read_bytes()).hexdigest()==args.pin,'deployment manifest pin changed')
    accepted_deployments,historical_suites=load_historical_enrollment_pins(
        manifest.parent,args.pin,include_suites=True)
    stage=secure_path(HOST/'credentials-staging-v1',True)
    cid,build_reader=internal_reader(token(stage/'jenkins-reader.token'))
    publisher=token(stage/'publisher.token'); discovery=StatusReader(token(stage/'discovery.token')); reader=StatusReader(publisher)
    require(discovery.current_user().get('id')==DISCOVERY and reader.current_user().get('id')==PUBLISHER,'GitLab account mismatch')
    runtime=Runtime(args.root,DockerSpool(cid),reader,discovery,StatusTransport(publisher),build_reader,args.pin,
                    accepted_deployments=accepted_deployments,
                    historical_suites=historical_suites)
    # Single daemon: no concurrent key issuance/observer state.
    import fcntl
    lock=os.open(runtime.root/'runtime.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        import stat
        st=os.fstat(lock); require(stat.S_ISREG(st.st_mode) and st.st_uid==os.getuid() and st.st_nlink==1 and stat.S_IMODE(st.st_mode)==0o600,'runtime lock')
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        def stop(*_): raise KeyboardInterrupt
        for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP): signal.signal(sig,stop)
        while True:
            runtime.tick()
            time.sleep(3)
    finally: runtime.close(); os.close(lock)


if __name__=='__main__':
    os.umask(0o077)
    try: main()
    except KeyboardInterrupt: pass
    except Exception: raise SystemExit('TRUSTED_RUNTIME_BLOCKED; inspect local state without secrets')
