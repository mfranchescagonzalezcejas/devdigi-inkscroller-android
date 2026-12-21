# WU1.7F / WU1.8 — ordinary CI hardening candidate

## Accepted evidence, not repeated

WU1.7E bounded acceptance `wu1.7e-closeout.VD4O0tWq`, exit 0, sealed.
MR !24 green #3215423140, red #3215510514 and canceled #3215521579.
Required successful external pipeline; skipped pipelines not accepted;
semi-linear merge history; automatic rebase disabled. No fixture merged.
Historical v1 deployment, spool, journal and evidence remain intact. Do not
re-run or migrate them automatically. No release, signing or PROD authority.

## Candidate controls

Inline Pipeline does not supply a per-run SCMRevisionAction. Branch indexing
is a wake-up signal, not a queue-time revision contract. On the first
trusted build entry, fetch the exact origin MR HEAD and develop target from
the configured trusted SCMSource, add and save SCMRevisionAction on that run,
and publish the selected hashes in its private request. Reject replay/manual
causes and unexpected preexisting revision actions. No candidate checkout,
no mutable per-job revision fallback. The host independently verifies the
selected hashes against current GitLab refs, fetched objects and the final
observer. If another commit arrives before selection, this attempt can select
the newer commit; no status may be attributed to an untested commit. Queue-time
immutability is not claimed. A real v2 acceptance remains required.
Current semi-linear GitLab policy requires rebase after a divergent target
change. A live v2 stale-target probe ran on MR !28 build #1, which recorded
target `00d270d`. After MR !29 advanced `develop` to `42e3c665`, Jenkins ended
the source build as `FAILURE`; the controller spool was blocked before key
issuance and evidence intake, so no stale success was published. GitLab still
reported the external pipeline as `running` after the failed Jenkins build and
source MR closure. Terminal status reconciliation remains pending; keep ordinary
CI disabled and do not mark overall WU1.8 complete.

The stale-only `canceled` coordinator change and regression tests are
implemented. The independently verified change and 210-test suite are
accepted; do not repeat them without a specific failure or changed code.
RDD is disabled for this clone only; the global setting remains on.
Native review did not complete: Gentle AI 5.3.0 returned a malformed
63-hex `paths_digest`, and the exact START was rejected before review
authority was created (`mutation_outcome=not_started`). No review receipt
or approval exists. The provider defect is recorded locally; the user
selected continue without reporting, so no GitHub report was submitted.

The following paragraphs are a historical checkpoint, superseded by the
owner-accepted operational closeout at the end of this document. The last
supplied journal snapshot for MR !28 build #1 reports
`phase=running`, `FINISH_INTENT=NO`, job/status `19135960750`, pipeline
`3220690162`, response ID `19135960750`, and no observed terminal result.
Fresh GitLab reads confirm MR !28 is closed/unmerged and pipeline #3220690162
still reports `running`, with no `finished_at`; the external commit-status
inventory request returned 404. The current `develop` tip and MR start SHA are
`42e3c66576c99c65c1a84ebbaa3dccfaecd13f88`, while the pipeline source remains
`c86e487a22d630bd27a09f97aadaa250589d93ce`. The authenticated GitLab read
session is the project-owner identity; the status contract requires a separate
publisher identity, so it was not used for a status POST. Jenkins identity could not be
verified: the runtime denied SSH, and the authorized `jenkins-cli` wrapper
depends on SSH, so it was not used as a workaround. Jira identity verification
returned unauthenticated access denied. No remote mutation, status POST/retry,
deployment, merge, or CI activation occurred. The user authorized these
operations, but the required Jenkins and Jira sessions are not available
through permitted routes in this runtime. Keep INK-275 open and ordinary CI
disabled until terminal status and all acceptance evidence are confirmed; no
native review receipt or approval is claimed. The verified follow-up scope for
INK-276 remains drafted in the ODD task record.

A separate v2 runtime, controller spool and agent root preserve all v1
proofs and journal lineage. No historical fixture is eligible for v2. Create
private active and sibling archive roots (0700) on the same filesystem.
Archive completed controller spools only after durable terminal observation,
verified journal binding, completed-build recheck and key absence. Atomic
rename frees the active inventory; no retained evidence is deleted. Block
new dispatches below 2 GiB free host or controller storage. Archive/agent
retention requires monitoring and an explicit reviewed offline pruning policy;
blocked/uncertain attempts need reconciliation, not silent deletion or retry.
Do not delete Jenkins MR job history or reuse build numbers. A new deployment
must not silently adopt old authority records with a different manifest pin.

The system service template runs as merce, not root, independent of login
sessions. Render fixed immutable host deployment and manifest pins; verify
systemd configuration and effective group/socket access. Existing Docker
access remains root-equivalent. Do not enable linger or change other units.
Install root-owned, start with Multibranch disabled, verify stable PID,
exclusive lock, credentials and spool reads across logout and restart. Only
then remove the fixture filter and enable ordinary MR discovery, conditional
on effective ACL, SCM revision proof, approved maintenance and merge policy.

## Quality

EditorConfig and outgoing-history Gitleaks are included. Every push still
requires the existing receipt or full local quality gate. Outgoing history
scanning runs even with a reusable receipt, scans the full feature delta after
a rebase, and does not change ordinary candidate path policy. Protected refs
remain prohibited; use force-with-lease only on explicitly rebased feature branches. Baseline 204 Python + 28
JVM; candidate adds nine runtime tests (213 Python + 28 JVM expected).
The standalone `tools/formatting` build pins Spotless 8.12.0 / ktlint 1.8.0.
ShellCheck and formatting audits remain nonblocking until baseline review; validate
actual Gradle/JDK compatibility and style baseline in an isolated cache before
making them mandatory. Do not change the accepted offline cache or silently
introduce a network dependency. Do not auto-format during a hook.

## Maintenance and closure interlocks

Ordinary CI deliberately rejects ci/, tools/, build logic and dotfiles.
This maintenance candidate cannot be accepted by widening that allowlist or
posting a fabricated green. Keep required pipelines on. Establish a separately
reviewed maintenance lane using trusted validation and exact tree/commit;
no automatic merge. Native GitLab approval is not mandatory at the accepted
baseline: no required rules, only one human project member. Do not approve
using the service accounts. Verify tier and real eligible human approval;
if unsupported, an owner review procedure is not a native hard gate.

Rotate service-account tokens with overlap: same identities and scopes,
private staged delivery, independent whoami, discovery credential update,
readback, then revoke old token. Never print tokens or store them in evidence.
Use a new expiry and monitor in advance; failed or uncertain mutation requires
reconciliation rather than replay. Preserve publisher ID for historical proof.

WU1.8 is not closed by this candidate. Require accepted maintenance integration,
new deployment, persistent activation, verified ACL and merge policy, retention
and credential lifecycle, quality decisions and final Jira/Notion readback.
No automatic merge, release or change to Music/PROD.

## MR30 maintenance attempt (2026-12-19)

The exact MR30 candidate is branch `feat/275-ci-stale-status-reconciliation`,
source `cac58399acaac1745db60ff385ecd1fd603d7590`, target
`42e3c66576c99c65c1a84ebbaa3dccfaecd13f88`, tree
`e50d2b082a582750d6f8adb7eefac57999f12081`. The local quality-gate evidence
is sealed and PASS; Gradle reports 28 JVM tests and successful DEV compile,
lint, APK and test APK tasks. The evidence did not include a dedicated
`test_runtime_identity.py` result; that focused suite was run once afterward
and passed 13/13. The full accepted suite/build was not repeated.

The r2 maintenance script checksum matches the supplied SHA-256, and the
attempt evidence manifest verifies. Failure occurred during the Jenkins job
creation precondition: Multibranch indexing was still active (`BranchIndexing`)
and the child-job idle assertion failed. The immediately prior read said
`MR30_JOB_ABSENT=PASS`; the failing assertion was before `f.createProject`,
and the exit containment check passed. No Maintenance-MR-30 build was launched
by that attempt; no build log, console log or maintenance proof exists in its
sealed directory. Its `LAST_STAGE=maintenance_job_execution` label is wrong:
the actual stage was job preparation. This is not a test/build failure.

The previous sealed Maintenance-MR-25 success is tied to a different source
SHA and must not be reused as MR30 proof. Current GitLab readback keeps MR !30
Draft with no head pipeline or pipeline record. Current Jenkins job existence
and activity must be freshly read before another attempt; wait for Multibranch
indexing and child jobs to drain, then recheck job absence and candidate binding
before the single build. Do not retry if state is uncertain. MR !28 remains
unreconciled; no status POST, deployment, merge or ordinary-CI activation has
occurred. INK-275 stays open and WU1.8 incomplete.

The failed r2 attempt left the fixed per-SHA agent workspace containing its
identity, pins, metadata and runner. Preserve it; an unchanged r2 rerun will
fail at `mkdir`. The procedure also arms cleanup before job creation and labels
the failed pre-create assertion as `maintenance_job_execution`. Any corrected
one-shot procedure must use a unique attempt path, wait for a stable idle
Multibranch/child-job read, classify creation vs. execution accurately, and
never disable a job without proving it belongs to that attempt.

Historical enrollment preservation is a deployment gate. The candidate now
supports an explicit historical-pin allowlist carried inside the active
deployment manifest; each old pin must resolve to a retained deployment whose
manifest validates. Enrollment files remain byte-identical and new enrollments
use the active pin. A fresh read-only host inventory is still required to build
the exact allowlist; no historical pins were guessed, and no deployment was
performed. No exact host deploy/rollback runbook was found locally.

The sealed MR30 maintenance runner expects 34 status-coordinator tests, but the
controller's success replay was pinned to 30. Test-first RED reproduced
`Python suite mismatch`; `ControllerAuthority.SUITES` now aligns all runner
counts. The controller suite is 20 tests and the live-runtime suite is 35 tests
after the historical-pin registry coverage. The complete local `ci/jenkins`
discovery suite passed 220 tests. The MR30 maintenance runner must expect
`(9,19,8,27,34,20,18,12,24,10,35)` and 227 tests including 11 hook tests;
its allowlist must include `controller_authority.py`, `test_controller_authority.py`,
`live_runtime.py` and `test_live_runtime.py`. The local implementation is
committed as `9529c4b77fd23ceb2412ef24e6f132bd33533c27`; the final protected
push passed the exact-tree gate for source tree
`6dc3071312e84e8617a9dd34b977ddf87f6e39ea`. Gitleaks, Python validators,
28 JVM tests, DEV lint/compile/APK/AndroidTest APK passed; Gradle reused 82/84
tasks. Device tests, live API tests and release were not run. MR !30 is now open
Draft at `c0888bde630dc9f539a5696a48990ad875bbe822` against
`42e3c66576c99c65c1a84ebbaa3dccfaecd13f88`, with no head pipeline or commit
status. This is a trusted external evidence and enrollment contract change
(Risk items 2, 3 and 5). Independent verification found that a retained
manifest could checksum a path outside its deployment; the candidate now
rejects unsafe paths before checksum execution, and the isolated path-traversal
recheck passed 1/1. The corrected one-shot maintenance procedure was updated
locally and passed shell/Python static syntax checks. User-supplied sealed
read-only inventory now reports Multibranch disabled, indexing and triggers
idle, child jobs not building or queued, and `Maintenance-MR-30` absent. This
is a preflight snapshot, not a maintenance-run receipt; the current runtime's
SSH deny still prevents this agent from executing the procedure. A fresh
GitLab read shows MR !28 pipeline #3220690162 running with no finish time. No
maintenance build, status publication, deployment, merge or CI activation
occurred.

The user-run r3 attempt exited before the maintenance-preparation stage:
`LAST_STAGE=preflight`, `SCRIPT_EXIT=1`, `MAINTENANCE_JOB_CONTAINMENT=NOT_NEEDED`,
and the sealed evidence contains only its result. The prior local evidence seals
and old-job script pin validate, while the script's clean-worktree precondition
fails because the two post-push QA/ODD note updates are still uncommitted. No
Jenkins read, job creation, build, status, or other remote operation occurred.
Resolve the exact-tree documentation update through the protected gate, then
refresh the one-shot candidate/tree/gate pins before another authorized run;
do not bypass the clean-tree guard.

## WU1.8 operational closeout — accepted evidence (2026-12-20)

The later owner-accepted closeout supersedes the earlier blocked r3 preflight
state above. MR !30 is integrated at develop baseline
`dabefab2029c86a1d8398347b2f4d0002368072e`; source
`106840539dc6fe2226a7df7426b723431d1fce0b` / tree
`adb5ba84d59a8e15b6a8b7231c778838e9f15daa`. External pipeline #3223422273
and Maintenance-MR-30 #1 both succeeded; the sealed proof records 227 Python
tests and 28 JVM tests. The v2 dispatcher, historical enrollment pins,
post-restart service identity (deployment manifest SHA-256
`5094cb8add09269e61543dd53946e8d87964469e6df243635b83b1f2ebb62acf`), ordinary
CI activation, and final SCM-indexing SUCCESS are owner-accepted evidence. No
accepted build was repeated for this documentation closeout.

MR !28 remains closed without merge; its GitLab external pipeline #3220690162
is terminal `canceled`, and the protected restore evidence passes. Jenkins
build #1 retains its original `FAILURE`. The Jenkins item was initially
restored enabled; after final SCM indexing reported `SUCCESS`, the later owner
readback confirmed `disabled=true`, `building=false`, and `queued=false`.
Historical build/job records are preserved. The configured historical-IID
filter excludes MR IIDs 1–30 from discovery. Keep the GitLab pipeline result,
Jenkins build result and later Jenkins item-state readback distinct.

Every eligible MR still requires a green pipeline and manual human review;
automatic merges remain prohibited. The MR30 maintenance lane does not create
a native approval rule. Mandatory Spotless/ktlint, native GitLab approval
enforcement, and automatic-pruning improvements are deferred to INK-276. This
document records the accepted operational result; the documentation-only
closeout MR still needs its ordinary CI and manual review.

## INK-275 ordinary retry integration — maintenance procedure (prepared, not deployed)

This procedure applies only to the separately reviewed maintenance candidate
based on `dabefab2029c86a1d8398347b2f4d0002368072e`. Do not modify the !31
worktree or reuse its old pipeline/status as proof for this candidate. No
deployment, Jenkins retry, status publication, or MR creation is recorded here.

The trusted host CLI is part of the pinned deployment, not candidate SCM. After
the implementation MR and its exact-candidate gates pass and the controlled
deployment is approved, the owner may issue one retry authorization from an
interactive administrative terminal using the current pinned deployment:

```bash
python3 -B -E -s <active-pinned-deployment>/ci/jenkins/retry_authorization.py issue \
  --mr <MR_IID> \
  --source-sha <SOURCE_SHA> \
  --ref <SOURCE_BRANCH> \
  --target-sha <CURRENT_DEVELOP_SHA> \
  --build-number <NEW_JENKINS_BUILD_NUMBER>
```

Replace every placeholder from owner-verified GitLab/Jenkins observations. The
command verifies it is running from the active pinned host deployment, reads the
latest terminal journal for that exact MR/source/ref, derives the prior pipeline
and job IDs from the journal, requires the new build number to increase, and
prompts for an exact phrase containing the candidate and prior pipeline/job
identity. It records the OS issuer identity and a 10-minute expiry. It does not
read candidate variables, Jenkins build
parameters, SCM files, or agent workspace files. One permit may be pending for
the prior terminal attempt; expiry does not permit reusing the same build
number. No permit is copied into the Jenkins request or agent dispatch.
The owner and dispatcher share the existing host OS identity; the permit records
that issuer identity and requires an interactive local operation. This is the
trusted host-account boundary, not protection against compromise of that account
or a compromised agent UID. Candidate code has no retry-auth field or access to
the private host permit store.

At runtime, the host privately and atomically retains a consumed audit record
before it may call `Coordinator.start(b, retry=True)`. That call keeps its
existing fresh-identity, terminal-journal, remote-history, build-order and
pending-intent checks. A mismatch consumes no status POST; an uncertain POST is
reconciled by the existing read-only recovery path and is never reposted.
Pipelines, jobs, terminal statuses, journals, claims, enrollments, deployments,
and prior audit records are retained.

The focused runtime changes are limited to `status_coordinator.py`,
`live_runtime.py`, `controller_authority.py`, and the new
`retry_authorization.py`; `test_live_runtime.py` and
`test_controller_authority.py` carry the focused probes. The inline request
schema, `status_contract.py`, and `attempt_orchestration.py` are unchanged; no
retry authorization is sent through the agent dispatch.

For maintenance evidence, use the exact new candidate's source/tree/pins and
allowlist; do not reuse !30's receipt, source identity, or authorization. The
new controller suite tuple is
`(9,19,8,27,34,20,18,12,24,10,55)` (236 Python suite tests plus 11 hook tests,
247 total Python tests).
Historical enrollments retain their own suite tuple only from the
SHA256SUMS-pinned deployment's literal `controller_authority.py`; old results
are never substituted for new-candidate evidence. The focused local retry and
authorization selection passed 21 `unittest` cases; one case uses synthetic
fixture data to verify historical suite-pin compatibility and does not replay a
historical receipt or build. The full `ci/jenkins` suite, Gradle/JVM gate,
device tests, smoke tests, maintenance build, and deployment were not run here.

After any authorized integration and controlled deployment, re-read `develop`,
MR !31 source/target, and the new ordinary pipeline/status identities. Preserve
!31's commits and do not assume its previous SHA or pipeline remains valid. Do
not retry the old candidate concurrently with validation against an updated
target. Merge and auto-merge remain separate, unauthorized actions.

## INK-275 runtime integration checkpoint (2026-12-21)

The preceding MR30 operational closeout and MR32 maintenance procedure
are retained as historical evidence. This checkpoint supersedes their
deployment and current ordinary-CI state where applicable.

MR !32 is integrated at develop baseline
`a4233f92557af7a024843b12f1bb6dbe99c6e7cc`.
The accepted maintenance candidate is
`36aff8ad2e92bca09c7f06f1b351f14b2d1bf33b`.
Maintenance-INK275-MR-32-R3 #1 and external pipeline #3225695735
succeeded. The accepted maintenance gate records 247 Python tests
and 28 JVM tests. Historical failed attempts remain preserved.

The controlled persistent runtime activation succeeded with deployment
manifest SHA-256
`c177759560c6ee9ccc245674ce5f211da856d3250f53f41f9ccd4d859683957f`.
The activation readiness check observed the initial lock-acquisition
delay and passed on its second attempt. Independent readback verified
the active and enabled service, exact deployment integrity, process
ownership, executable arguments, main-PID lock ownership, stable
invocation identity, and zero unexpected restarts.

The trusted controller factory and historical enrollment compatibility
were verified. Historical journals and terminal results remain preserved.
The ordinary Multibranch remains intentionally disabled pending controlled
MR !31 recovery and acceptance of the updated runtime.

MR !31's previous successful pipeline belongs to an older source SHA.
Its later external pipeline #3224619119 is canceled; Jenkins MR-31
build #2 retains FAILURE. Neither result establishes success for the
reconciled candidate against the current develop baseline.

No retry permit has been issued for the reconciled candidate.
The authorization requirement must be determined from its exact
source/ref lineage and the trusted runtime contract before scheduling
another ordinary build.

WU1.8 and INK-275 remain open pending the required ordinary CI result,
manual human review, operational acceptance, and final closeout.
No native mandatory approval rule, automatic merge, release, or INK-276
implementation is established by this checkpoint.
