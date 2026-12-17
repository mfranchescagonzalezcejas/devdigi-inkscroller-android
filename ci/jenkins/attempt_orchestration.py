"""Non-operational controller orchestration reference.

No CLI, live status publisher, credential loading, Jenkins job creation or SCM
execution. Adapters are trusted caller interfaces, not inputs from an MR.
The bridge must isolate the ephemeral key from the candidate sandbox and deliver
only a private, independently reconstructed controller envelope. This module
cannot establish those operational facts by itself.
"""
from dataclasses import dataclass
from pathlib import Path
import secrets

from controller_authority import ControllerAuthority
from evidence_intake import enroll, KINDS
from evidence_transport import receive_evidence
from mr_contract import Identity, PROJECT, diff_paths, git, require, validate_metadata
from status_contract import Binding, OWNER, authorize, begin, inventory, terminal, controller

AGENT = 'victus-android'


@dataclass(frozen=True)
class RuntimeSelection:
    job: str
    build_number: int
    agent: str
    build_url: str

    def verify(self, binding):
        require(self.job == binding.job and type(self.build_number) is int and
                self.build_number == binding.build_number and self.agent == AGENT and
                self.build_url == binding.url, 'unexpected trusted runtime selection')


def bind_discovered(repo, mr, source_tip, target_tip, selection, publisher_id):
    """Derive an ordinary CI binding from trusted observations, never a user note.

    repo must be a private controller-prepared Git object store fetched from the
    fixed project, with candidate/target refs. The caller must authenticate the
    MR/branch/runtime observations; a webhook body alone is not authoritative.
    Scope is checked before enrollment; prepare() rechecks the fetched bundle.
    """
    require(isinstance(mr, dict) and isinstance(selection, RuntimeSelection),
            'trusted discovery/selection required')
    source = git(repo, 'rev-parse', 'refs/heads/candidate').decode().strip()
    target = git(repo, 'rev-parse', 'refs/heads/target').decode().strip()
    require(source == source_tip and target == target_tip, 'discovered refs changed')
    identity = Identity.parse(dict(project=PROJECT, iid=mr.get('iid'), owner=OWNER,
                                   source=source, target=target,
                                   tree=git(repo, 'rev-parse', 'refs/heads/candidate^{tree}').decode().strip()))
    ref = validate_metadata(identity, mr)
    binding = Binding(identity, ref, selection.build_number, publisher_id)
    selection.verify(binding)
    report = diff_paths(repo, identity)
    return binding, report


class Attempt:
    """One controller-owned attempt; first-attempt planning only, no POST.

    Registration is durable via enroll(); a lost process/key blocks that attempt.
    No implicit recovery, retry, or key persistence. The existing Coordinator
    owns any future status journal; this class only calculates plans. Runtime
    selection must come from a trusted controller observation, not candidate JSON.
    """
    def __init__(self, root, build_reader, deployment, status_reader, binding, selection):
        require(isinstance(binding, Binding) and isinstance(selection, RuntimeSelection), 'trusted binding/selection required')
        selection.verify(binding)
        self.authority = ControllerAuthority(Path(root), build_reader, deployment)
        self.reader = status_reader
        self.binding = binding
        self.selection = selection
        self._phase = 'new'
        self._enrollment = None

    @property
    def phase(self):
        return self._phase

    def _check_eligibility(self, pipeline_id=None):
        self.selection.verify(self.binding)
        authorize(self.binding, **self.reader.snapshot(self.binding),
                  user=self.reader.current_user(), pipeline_id=pipeline_id)

    def _inventory(self):
        statuses, pipelines = self.reader.status_inventory(self.binding)
        pipe, jobs = inventory(self.binding, statuses, pipelines)
        require(len(statuses) == len(jobs), 'unexpected other status context')
        return statuses, pipelines, pipe, jobs

    def prepare(self):
        """Plan running status after eligibility, without requiring merge approval."""
        require(self._phase == 'new', 'attempt already prepared')
        self._phase = 'blocked'
        self._check_eligibility()
        _, _, pipe, jobs = self._inventory()
        require(pipe is None and not jobs, 'existing status requires separate reconciliation')
        a, b = self.authority, self.binding
        self._enrollment = enroll(a.root, b, a.reader, a.deployment)
        self._check_eligibility()
        statuses, pipelines, _, _ = self._inventory()
        plan = begin(b, a.record(b), statuses, pipelines)
        self._phase = 'enrolled'
        return plan

    def transfer(self, kind, bridge):
        """Run one trusted synthetic bridge and intake, never run candidate code.

        bridge(binding, enrollment, kind, key) returns a reconstructed private
        controller directory. It must not retain the key or expose it to SCM,
        process arguments, logs, environment or the sandbox. Caller must enforce
        deadlines, cleanup, channel identity, immutable staging and resource limits.
        Python bytes cannot guarantee zeroization; this drops the local reference.
        """
        require(self._phase == 'enrolled' and kind in KINDS, 'attempt not ready or kind invalid')
        self._phase = 'blocked'
        a, b = self.authority, self.binding
        key = None
        try:
            self._check_eligibility()
            require(a.enrollment(b)[1] == self._enrollment, 'enrollment changed')
            controller(b, a.record(b), finished=False)
            key = secrets.token_bytes(32)
            # Copy the enrollment from durable storage, not a mutable object shared
            # with the bridge. The original expected enrollment is kept private.
            root = bridge(b, a.enrollment(b)[1], kind, key)
            self._check_eligibility()
            require(a.enrollment(b)[1] == self._enrollment, 'enrollment changed after transfer')
            result = receive_evidence(a, b, self._enrollment, kind, key, root)
            self._phase = 'intake'
            return result
        finally:
            key = None

    def terminal_plan(self, job_id, pipeline_id):
        """Independent completed-build proof and existing pure terminal policy.

        An operational failure with no intake is classified by the existing
        authority, not by a fabricated successful receipt. No POST or retry.
        """
        require(self._phase in ('enrolled', 'blocked', 'intake') and
                self._enrollment is not None, 'no enrolled attempt')
        a, b = self.authority, self.binding
        self._check_eligibility(pipeline_id)
        require(a.enrollment(b)[1] == self._enrollment, 'enrollment changed')
        statuses, pipelines, _, _ = self._inventory()
        record = a.record(b)
        proof = a.evidence(b)
        plan = terminal(b, record, proof, statuses, pipelines, job_id, pipeline_id)
        self._check_eligibility(pipeline_id)
        require(a.record(b) == record and a.evidence(b) == proof, 'terminal proof changed')
        statuses, pipelines, _, _ = self._inventory()
        require(terminal(b, record, proof, statuses, pipelines, job_id, pipeline_id) == plan,
                'terminal inventory changed')
        return plan
