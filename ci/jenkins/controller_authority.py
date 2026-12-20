"""Read-only Jenkins adapter and independent evidence replay.
Enrollment and intake must be created by a controller-owned trusted process.
No CLI, live status writing, or trust in candidate-supplied registration.
"""
import base64
import json
from pathlib import Path
import re
import tempfile
import urllib.request

from execution_evidence import digest, directory, json_at, verify_success, verify_failure
from mr_contract import MIB, read_at, require, Rejected
from status_contract import Binding, GATES, NoRedirect, controller, positive, unique
from status_coordinator import private

# Pinned by the reviewed deployment; test suite additions require explicit revision.
SUITES = (9,19,8,27,34,20,18,12,24,10,55)


def sha256(value):
    return isinstance(value,str) and re.fullmatch(r'[0-9a-f]{64}',value) is not None


class JenkinsReader:
    """Fixed build URL; authenticated, bounded, no redirects and no environment proxy."""
    def __init__(self, username, token, opener=None):
        require(all(isinstance(x,str) and x.strip() and '\n' not in x and '\r' not in x
                    for x in (username,token)) and ':' not in username,'read credential required')
        self._auth='Basic '+base64.b64encode((username+':'+token).encode()).decode('ascii')
        self._open=(opener or urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())).open

    def build(self,b):
        require(isinstance(b,Binding),'binding required')
        request=urllib.request.Request(b.url+'api/json?tree=number,url,queueId,timestamp,building,result',
                                      headers={'Authorization':self._auth,'Accept':'application/json'})
        try:
            with self._open(request,timeout=15) as response:
                require(response.status==200,'Jenkins read failed')
                raw=response.read(MIB+1)
                require(len(raw)<=MIB,'Jenkins response limit')
                return json.loads(raw.decode('utf-8'),object_pairs_hook=unique)
        except (OSError,ValueError):
            raise Rejected('Jenkins build observation unavailable') from None


class ControllerAuthority:
    """Coordinator interface. The root is private controller storage, not agent scratch.

    Enrollment must precede execution, bind actual queue ID/timestamp and deployment.
    An authenticated intake process must retain receipt and artifacts with the intake
    record bound to that enrollment. Neither file is supplied by candidate code.
    This adapter validates contents, not the as-yet undeployed intake transport.
    """
    def __init__(self, root, reader, deployment_sha256, accepted_deployments=(),
                 historical_suites=None):
        self.root=Path(root)
        require(self.root.is_absolute() and self.root.resolve(strict=True)==self.root,'controller root')
        private(self.root,True)
        require(sha256(deployment_sha256),'deployment pin')
        require(isinstance(accepted_deployments,(tuple,list,set,frozenset)) and
                len(accepted_deployments)<=128 and
                all(sha256(pin) for pin in accepted_deployments),'historical deployment pins')
        self.reader,self.deployment=reader,deployment_sha256
        accepted=frozenset(accepted_deployments)|{deployment_sha256}
        suites=dict(historical_suites or {})
        require(all(sha256(pin) and pin in accepted and pin != deployment_sha256 and
                    isinstance(counts,tuple) and len(counts)==len(SUITES) and
                    all(positive(count) for count in counts)
                    for pin,counts in suites.items()), 'historical suite contracts')
        self.accepted_deployments=accepted
        self.historical_suites=suites

    def enrollment(self,b):
        private(self.root,True)
        run=self.root/f'MR-{b.identity.iid}-{b.build_number}'
        private(run,True)
        data=json_at(run,'enrollment.json')
        require(isinstance(data,dict) and set(data)=={'binding','queue_id','timestamp','deployment_sha256'} and
                data['binding']==b.exact() and positive(data['queue_id']) and positive(data['timestamp']) and
                data['deployment_sha256'] in self.accepted_deployments,'controller enrollment mismatch')
        private(run/'enrollment.json')
        return run,data

    def record(self,b):
        _,enrollment=self.enrollment(b)
        build=self.reader.build(b)
        expected=dict(number=b.build_number,url=b.url,queueId=enrollment['queue_id'],timestamp=enrollment['timestamp'])
        require(isinstance(build,dict) and all(type(build.get(k)) is type(v) and build[k]==v for k,v in expected.items()) and
                type(build.get('building')) is bool,'Jenkins build identity mismatch')
        record=dict(binding=b.exact(),building=build['building'],result=build.get('result'),
                    queue_id=enrollment['queue_id'],timestamp=enrollment['timestamp'],
                    deployment_sha256=enrollment['deployment_sha256'])
        controller(b,record,finished=not record['building'])
        return record

    def evidence(self,b):
        run,enrollment=self.enrollment(b)
        record=self.record(b)
        outcome=controller(b,record,finished=True)
        # Unclassified outcomes can only be canceled by the status contract.
        if outcome not in ('SUCCESS','FAILURE'): return None
        intake_path=run/'intake.json'
        if not intake_path.exists() and not intake_path.is_symlink():
            require(outcome!='SUCCESS','success intake missing')
            return None
        private(intake_path)
        intake=json_at(run,'intake.json')
        require(isinstance(intake,dict) and set(intake)=={'enrollment','kind','receipt_sha256','manifest_sha256'} and
                intake['enrollment']==enrollment and sha256(intake['receipt_sha256']) and
                sha256(intake['manifest_sha256']),'intake identity mismatch')
        success=outcome=='SUCCESS'
        require(intake['kind']==('pass' if success else 'android_jvm'),'intake outcome mismatch')
        source=run/'retained'; private(source,True)
        name='receipt.json' if success else 'failure-receipt.json'
        with directory(source) as fd:
            require(digest(read_at(fd,name,MIB))==intake['receipt_sha256'],'receipt pin mismatch')
        with tempfile.TemporaryDirectory(prefix='replay-',dir=run) as tmp:
            destination=Path(tmp)/'verified'
            suites=(SUITES if enrollment['deployment_sha256']==self.deployment else
                    self.historical_suites.get(enrollment['deployment_sha256']))
            require(not success or suites is not None,
                    'historical suite contract unavailable')
            result=(verify_success(source,b.identity,destination,suites) if success
                    else verify_failure(source,b.identity,destination))
        require(result['manifest_sha256']==intake['manifest_sha256'],'intake manifest mismatch')
        require(self.record(b)==record,'build changed during evidence verification')
        if success:
            return dict(binding=b.exact(),kind='controller-verified-pass-v1',complete=True,
                        gates=dict.fromkeys(GATES,True),manifest_sha256=result['manifest_sha256'])
        return dict(binding=b.exact(),kind='controller-verified-candidate-failure-v1',failure='android_jvm',
                    service_cleanup=True,cache_integrity=True,manifest_sha256=result['manifest_sha256'])
