"""Pure status policy and bounded GitLab transport for a future trusted controller.

No CLI, credentials loading, Jenkins deployment, or authority derived from SCM.
The caller must authenticate controller records and serialize/retain attempts.
"""
from dataclasses import dataclass
import json
import re
import urllib.error
import urllib.parse
import urllib.request

from mr_contract import Identity, PROJECT, BRANCH, require, validate_metadata, Rejected

OWNER = 18224811
CONTEXT = 'jenkins/inkscroller-mr-gate'
JOB_ROOT = 'DevDigi-InkScroller-CI/GitLab-Multibranch'
BUILD_ROOT = 'https://jenkins.devdigi.dev/job/DevDigi-InkScroller-CI/job/GitLab-Multibranch/job/'
API = 'https://gitlab.com/api/v4'
MAX_RESPONSE = 2 * 1024**2
GATES = frozenset(('gitleaks', 'python', 'aar', 'jvm', 'lint', 'apk',
                   'android_test_apk', 'artifact_validation', 'cache_integrity',
                   'service_cleanup', 'scratch_cleanup'))
STATES = frozenset(('running', 'success', 'failed', 'canceled'))
TERMINAL = STATES - {'running'}


def positive(x):
    return type(x) is int and x > 0


@dataclass(frozen=True)
class Binding:
    identity: Identity
    ref: str
    build_number: int
    publisher_id: int

    def __post_init__(self):
        require(isinstance(self.identity, Identity) and
                Identity.parse(self.identity.__dict__) == self.identity and
                self.identity.owner == OWNER, 'identity/owner')
        require(isinstance(self.ref, str) and BRANCH.fullmatch(self.ref), 'source ref')
        require(all(positive(x) for x in (self.build_number, self.publisher_id))
                and self.publisher_id != OWNER, 'separate publisher identity required')

    @property
    def job(self):
        return f'{JOB_ROOT}/MR-{self.identity.iid}'

    @property
    def url(self):
        return f'{BUILD_ROOT}MR-{self.identity.iid}/{self.build_number}/'

    def exact(self):
        return dict(schema=2, identity=self.identity.__dict__, ref=self.ref,
                    build_number=self.build_number, job=self.job, build_url=self.url,
                    publisher_id=self.publisher_id)


def authorize(b, mr, source_tip, target_tip, user, *, pipeline_id=None):
    """Execution eligibility only; no MR approval gate. Use fresh trusted reads."""
    require(validate_metadata(b.identity, mr) == b.ref, 'MR ref changed')
    require(source_tip == b.identity.source and target_tip == b.identity.target, 'branch moved')
    require(isinstance(user, dict) and type(user.get('id')) is int and user['id'] == b.publisher_id, 'publisher changed')
    if pipeline_id is not None:
        head = mr.get('head_pipeline')
        require(positive(pipeline_id) and isinstance(head, dict) and
                head.get('id') == pipeline_id and head.get('sha') == b.identity.source and
                head.get('ref') == b.ref, 'MR head pipeline changed or unavailable')


def authorize_stale_target_cancel(b, mr, source_tip, target_tip, user, *, pipeline_id=None):
    """Allow only a non-success terminalization when the exact source's target moved."""
    require(isinstance(mr, dict), 'invalid MR')
    require(all(type(mr.get(k)) is int and mr[k] == PROJECT
                for k in ('project_id', 'source_project_id', 'target_project_id')),
            'wrong project/fork')
    require(type(mr.get('iid')) is int and mr['iid'] == b.identity.iid,
            'wrong MR')
    require(mr.get('state') in ('opened', 'closed') and mr.get('draft') is False and
            mr.get('work_in_progress') is not True, 'stale-cancel MR state')
    require(isinstance(mr.get('author'), dict) and mr['author'].get('id') == b.identity.owner,
            'not owner-authored')
    require(mr.get('target_branch') == 'develop', 'target must be develop')
    branch = mr.get('source_branch')
    require(isinstance(branch, str) and branch == b.ref and BRANCH.fullmatch(branch),
            'source changed')
    require(mr.get('sha') == b.identity.source and source_tip == b.identity.source,
            'source changed')
    refs = mr.get('diff_refs')
    require(isinstance(refs, dict) and refs.get('head_sha') == b.identity.source,
            'source diff changed')
    require(isinstance(target_tip, str) and re.fullmatch(r'[0-9a-f]{40}', target_tip) and
            target_tip != b.identity.target, 'target is not stale')
    require(isinstance(user, dict) and type(user.get('id')) is int and
            user['id'] == b.publisher_id, 'publisher changed')
    if pipeline_id is not None:
        head = mr.get('head_pipeline')
        require(positive(pipeline_id) and isinstance(head, dict) and
                head.get('id') == pipeline_id and head.get('sha') == b.identity.source and
                head.get('ref') == b.ref, 'MR head pipeline changed or unavailable')


def controller(b, record, *, finished):
    """Record is controller-owned, not a worker-provided assertion."""
    require(isinstance(record, dict) and record.get('binding') == b.exact(), 'controller build binding')
    require(record.get('building') is (not finished), 'controller completion mismatch')
    result = record.get('result')
    require(result in ('SUCCESS', 'FAILURE', 'ABORTED', 'UNSTABLE', 'NOT_BUILT')
            if finished else result is None, 'controller build result')
    return result


def inventory(b, statuses, pipelines):
    """Inputs are complete paginated inventories for exact source SHA and ref.
    Initial deployment permits one external pipeline, no ambiguous duplicates.
    """
    require(isinstance(statuses, list) and isinstance(pipelines, list), 'inventory types')
    matching = []
    for p in pipelines:
        require(isinstance(p, dict), 'malformed pipeline')
        if p.get('sha') == b.identity.source and p.get('ref') == b.ref:
            require(positive(p.get('id')) and p.get('project_id') == PROJECT and
                    p.get('source') == 'external', 'unexpected pipeline')
            matching.append(p)
    require(len(matching) <= 1, 'ambiguous pipelines')
    pipeline = matching[0] if matching else None
    jobs = []
    for s in statuses:
        require(isinstance(s, dict), 'malformed status')
        if (s.get('sha'), s.get('ref'), s.get('name')) != (b.identity.source, b.ref, CONTEXT):
            continue
        author = s.get('author')
        require(pipeline is not None and positive(s.get('id')) and
                s.get('pipeline_id') == pipeline['id'] and s.get('allow_failure') is False and
                isinstance(author, dict) and author.get('id') == b.publisher_id and
                s.get('status') in STATES, 'unexpected status authority/state')
        jobs.append(s)
    require(len({s['id'] for s in jobs}) == len(jobs), 'duplicate status identity')
    return pipeline, sorted(jobs, key=lambda s: s['id'])


def begin(b, record, statuses, pipelines):
    controller(b, record, finished=False)
    pipe, jobs = inventory(b, statuses, pipelines)
    # First attempt only in this initial contract. Retry/replay reconciliation
    # must be explicit, not a second implicit POST to the same SHA/ref.
    require(pipe is None and not jobs, 'existing pipeline/attempt requires reconciliation')
    return fields(b, 'running')


def fields(b, state, pipeline_id=None):
    require(state in STATES, 'unsupported transition')
    require((pipeline_id is None and state == 'running') or positive(pipeline_id), 'pipeline binding')
    result = dict(state=state, name=CONTEXT, ref=b.ref, target_url=b.url,
                  description=f'MR !{b.identity.iid}; target {b.identity.target[:12]}; build {b.build_number}')
    if pipeline_id is not None:
        result['pipeline_id'] = str(pipeline_id)
    return result


def active(b, statuses, pipelines, job_id, pipeline_id, *, state='running'):
    pipe, jobs = inventory(b, statuses, pipelines)
    require(positive(job_id) and positive(pipeline_id) and pipe is not None and
            pipe['id'] == pipeline_id and jobs and jobs[-1]['id'] == job_id and
            jobs[-1]['target_url'] == b.url and jobs[-1]['status'] == state, 'active attempt mismatch')
    require(pipe.get('status') in ({'canceled', 'failed'} if state == 'canceled' else {state}),
            'aggregate pipeline state mismatch')
    return jobs[-1]


def terminal(b, record, evidence, statuses, pipelines, job_id, pipeline_id, *, stale_target=False):
    """Plan a terminal transition, never a permission to merge.
    Caller first revalidates authorize() and the persisted attempt, and verifies
    evidence provenance independently of candidate code.
    """
    outcome = controller(b, record, finished=True)
    active(b, statuses, pipelines, job_id, pipeline_id)
    if stale_target:
        state = 'canceled'
    elif outcome == 'SUCCESS':
        require(isinstance(evidence, dict) and evidence.get('binding') == b.exact() and
                evidence.get('kind') == 'controller-verified-pass-v1' and
                evidence.get('complete') is True and isinstance(evidence.get('gates'), dict) and
                set(evidence['gates']) == GATES and all(v is True for v in evidence['gates'].values()) and
                isinstance(evidence.get('manifest_sha256'), str) and
                re.fullmatch(r'[0-9a-f]{64}', evidence['manifest_sha256']), 'complete trusted success evidence required')
        state = 'success'
    elif (outcome == 'FAILURE' and isinstance(evidence, dict) and
          evidence.get('binding') == b.exact() and evidence.get('kind') == 'controller-verified-candidate-failure-v1' and
          evidence.get('failure') in ('android_jvm', 'android_compile', 'android_lint') and
          evidence.get('service_cleanup') is True and evidence.get('cache_integrity') is True):
        state = 'failed'
    else:
        # Do not misrepresent infra/timeout/cancellation as a candidate failure.
        state = 'canceled'
    return fields(b, state, pipeline_id)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON key')
        result[key] = value
    return result


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise Rejected('status redirect rejected')


class StatusTransport:
    """Fixed-project, bounded single POST. No implicit retries.

    Only call after a trusted serialized policy decision. Reconcile uncertain
    POSTs through fresh GET inventory, never blind retry. Token never logged.
    """
    def __init__(self, token, opener=None):
        require(isinstance(token, str) and bool(token.strip()) and '\r' not in token and '\n' not in token,
                'publisher token required')
        self._token = token
        self._open = (opener or urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())).open

    def post(self, b, planned, expected_job_id=None):
        require(isinstance(planned, dict), 'status plan')
        state = planned.get('state')
        pid = planned.get('pipeline_id')
        require(pid is None or (isinstance(pid, str) and pid.isdigit() and int(pid) > 0), 'pipeline ID')
        require(planned == fields(b, state, int(pid) if pid else None), 'plan identity')
        require((state == 'running' and expected_job_id is None) or
                (state in TERMINAL and pid is not None and positive(expected_job_id)), 'transition identity')
        request = urllib.request.Request(f'{API}/projects/{PROJECT}/statuses/{b.identity.source}',
            data=urllib.parse.urlencode(planned).encode('ascii'), method='POST',
            headers={'PRIVATE-TOKEN': self._token, 'Content-Type': 'application/x-www-form-urlencoded',
                     'Accept': 'application/json'})
        try:
            with self._open(request, timeout=15) as response:
                require(response.status == 201, 'unexpected HTTP status; reconcile read-only')
                raw = response.read(MAX_RESPONSE + 1)
                require(len(raw) <= MAX_RESPONSE, 'status response size')
                data = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
        except (OSError, ValueError) as exc:
            raise Rejected('POST outcome uncertain; reconcile read-only') from exc
        require(isinstance(data, dict) and positive(data.get('id')) and
                (expected_job_id is None or data['id'] == expected_job_id) and
                all(type(data.get(k)) is type(v) and data[k] == v for k, v in dict(sha=b.identity.source, ref=b.ref, name=CONTEXT,
                    status=state, target_url=b.url, allow_failure=False).items()) and
                isinstance(data.get('author'), dict) and data['author'].get('id') == b.publisher_id,
                'POST response binding mismatch; reconcile read-only')
        return data


class StatusReader:
    """Fixed-project, bounded reads; inject separate credentials where needed.

    GitLab's status response need not include pipeline_id. Bind it through a
    pipeline-filtered query and reconcile with the complete unfiltered inventory.
    Caller must independently re-read before/after any publication.
    """
    def __init__(self, token=None, opener=None):
        require(token is None or (isinstance(token, str) and token.strip() and
                '\r' not in token and '\n' not in token), 'invalid reader token')
        self._token = token
        self._open = (opener or urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())).open

    def _get(self, path, **params):
        url = API + path + ('?' + urllib.parse.urlencode(params) if params else '')
        headers = {'Accept':'application/json'}
        if self._token is not None:
            headers['PRIVATE-TOKEN'] = self._token
        try:
            with self._open(urllib.request.Request(url, headers=headers), timeout=15) as response:
                require(response.status == 200, 'unexpected GET response')
                raw = response.read(MAX_RESPONSE+1)
                require(len(raw) <= MAX_RESPONSE, 'GET response size')
                return json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
        except (OSError, ValueError) as exc:
            raise Rejected('GitLab metadata unavailable') from exc

    def _pages(self, path, **params):
        items, seen = [], set()
        for page in range(1,11):
            batch = self._get(path, **params, page=page, per_page=100)
            require(isinstance(batch, list) and len(batch) <= 100, 'invalid page')
            for item in batch:
                require(isinstance(item, dict) and positive(item.get('id')) and item['id'] not in seen,
                        'duplicate or invalid paginated ID')
                seen.add(item['id']); items.append(item)
            if len(batch) < 100:
                return items
        raise Rejected('inventory pagination limit')

    def current_user(self):
        require(self._token is not None, 'authenticated publisher identity required')
        return self._get('/user')

    def snapshot(self, b):
        root = f'/projects/{PROJECT}'
        mr = self._get(f'{root}/merge_requests/{b.identity.iid}')
        source = self._get(f'{root}/repository/branches/{urllib.parse.quote(b.ref,safe="")}')
        target = self._get(f'{root}/repository/branches/develop')
        for branch, name in ((source,b.ref),(target,'develop')):
            require(isinstance(branch, dict) and branch.get('name') == name and
                    isinstance(branch.get('commit'),dict), 'branch metadata')
        return dict(mr=mr, source_tip=source['commit'].get('id'), target_tip=target['commit'].get('id'))

    def status_inventory(self, b):
        root = f'/projects/{PROJECT}'
        path = f'{root}/repository/commits/{b.identity.source}/statuses'
        params = dict(ref=b.ref, all='true')
        all_status = self._pages(path, **params)
        summaries = self._pages(root+'/pipelines', sha=b.identity.source, ref=b.ref)
        require(len(summaries) <= 1, 'ambiguous pipeline inventory')
        pipes, statuses = [], []
        for summary in summaries:
            pid = summary['id']
            pipe = self._get(f'{root}/pipelines/{pid}')
            require(isinstance(pipe, dict) and pipe.get('id') == pid and pipe.get('sha') == b.identity.source
                    and pipe.get('ref') == b.ref, 'pipeline identity')
            pipes.append(pipe)
            for status in self._pages(path, **params, pipeline_id=pid):
                require('pipeline_id' not in status or status['pipeline_id'] == pid, 'filtered status pipeline mismatch')
                statuses.append(status | {'pipeline_id':pid})
        def normalize(s):
            return {k:v for k,v in s.items() if k != 'pipeline_id'}
        require(sorted(map(normalize, all_status),key=lambda s:s['id']) ==
                sorted(map(normalize,statuses),key=lambda s:s['id']), 'unfiltered/filtered status inventories disagree')
        inventory(b,statuses,pipes)
        return statuses,pipes
