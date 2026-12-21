# InkScroller Android — CI

Scope: native Kotlin/Compose client only. Flutter release maintenance uses
its existing repository and workflow. GitLab project 90401187 is authoritative;
GitHub is the downstream mirror. No release or production CI in this unit.

## Historical operational acceptance — WU1.8 (2026-12-20)

The owner-accepted WU1.8 operational closeout is tied to develop baseline
`dabefab2029c86a1d8398347b2f4d0002368072e`. MR !30 integrated source
`106840539dc6fe2226a7df7426b723431d1fce0b` (tree
`adb5ba84d59a8e15b6a8b7231c778838e9f15daa`) with pipeline #3223422273
`SUCCESS`. The sealed Maintenance-MR-30 #1 proof records 227 Python tests and
28 JVM tests; it was not rerun. The trusted v2 dispatcher is deployed and
verified persistent after restart with historical enrollment pins preserved
(deployment manifest SHA-256 `5094cb8add09269e61543dd53946e8d87964469e6df243635b83b1f2ebb62acf`).
MR !28 is closed without merge and its GitLab external pipeline #3220690162 is
terminal `canceled`; Jenkins build #1 retains its original `FAILURE`. The Jenkins
item was initially restored enabled. After final SCM indexing reported
`SUCCESS`, the later owner readback confirmed `disabled=true`, `building=false`,
and `queued=false`. The maintenance restore completed. Ordinary CI is enabled with a
PeriodicFolderTrigger, and the owner-accepted final SCM indexing result is
`SUCCESS`. Historical job/build records are retained; the final source filter
excludes historical MR IIDs 1–30 from discovery. Do not conflate the initial
enabled restoration with the later post-indexing owner readback (`disabled=true`);
the item is idle and has no active or queued child build.

Every eligible MR still requires a green pipeline and manual human review;
automatic merges remain prohibited. The operational closeout does not claim a
native mandatory GitLab approval rule. Mandatory Spotless/ktlint, native GitLab
approval enforcement, and automatic-pruning improvements are separate INK-276
technical follow-ups. The WU1.7C–WU1.7D sections below are historical development
checkpoints, not the current deployment state.

## Current integration checkpoint — 2026-12-21

MR !32 is integrated at develop baseline `a4233f92557af7a024843b12f1bb6dbe99c6e7cc`.
The trusted ordinary retry authorization implementation is part of this
baseline. Its maintenance evidence is distinct from the earlier MR !30
acceptance. See [CI finalization](qa/ci-finalization.md) for the runtime
checkpoint and retry procedure.

MR !31 still requires exact-candidate ordinary CI and manual review.
Do not reuse a previous candidate's pipeline as acceptance evidence.
WU1.8 final closure remains conditional on this delivery.

## WU1.7C: diagnostic baseline

Controller Jenkins 2.580.3 LTS/JDK25 on hp-server-2; existing victus-android
SSH agent has one exclusive executor. GitLab Branch Source and Inline Pipeline
are available. No InkScroller job has been created or activated. The agent
shares the owner UID; workspaces alone are not a security boundary.

The owner-operated bootstrap executed the accepted integrated develop commit
7284a7a550872bf88f039a3d0581d9afdf65d1a6 (tree
4f7c5717c78e1db3f35ec2afa18857cd97f4b7e2). Seed mode resolves dependencies
with networking enabled ONLY for the reviewed baseline, from a clean Gradle
home without personal configuration. It is not a network allowlist. It must
never be used for unreviewed candidates. Copy only its modules-2 dependency
cache, excluding locks/gc.properties, into a separate project cache. Verify
its inventory and checksums; mount it read-only via GRADLE_RO_DEP_CACHE.
Offline mode uses a new workspace and empty writable Gradle home. No personal
or Music Gradle cache is mounted. Dependency verification/locking beyond this
cache inventory is future work; this is not a supply-chain attestation.

The diagnostic launcher and worker under ci/jenkins reproduce the exercised
namespace and task contract. The first seed failed before the worker started
when remounting the synthetic /input parent. R2 uses a dedicated input directory
with a direct read-only bind, containing only the bundle, worker and hosts fixture.
The original failure is retained privately. Host orchestration is owner-operated and outside
the checkout during execution; these scripts must NOT be loaded from candidate
SCM by Jenkins. The host selects an exact bundle SHA/tree and SDK/JDK/Gradle
paths, provides a new private work directory and trusted input directory, and
holds the existing shared worker locks. The launcher checks systemd limits:
5 GiB high, 6 GiB max, zero swap, 3 CPUs, 512 tasks; 20-minute service runtime.
Bubblewrap isolates PID and, in offline mode, network; hides host home and
Docker sockets, clears environment and mounts SDK/JDK/Gradle read-only.

The baseline diagnostic uses a dedicated disk-backed writable scratch directory
for the already-reviewed source, not a trusted artifact export boundary for
unreviewed MRs. The host verifies JVM XML, lint XML, APK ZIP integrity and the
cache inventory. Evidence and debug APKs remain private. Resource limits are
not a clean-build benchmark or a guarantee of availability for all future builds.

Ordinary tasks: DEV AAR metadata, JVM, lint, application APK and AndroidTest APK.
Python policy/report tests and Gitleaks run offline. No connected tests, backend
requests or release operations are included. The task list mirrors tools/validate;
CI does not rely on the candidate wrapper or local hook evidence.

## Before remote CI activation

- Use a controller-owned pipeline, exact same-project MR and source/target binding,
  explicit trusted execution authorization and independently validated outcomes.
- Reject unreviewed candidates, forks and candidate-defined orchestration.
- Establish bounded and independently verified artifact transport before allowing
  MR execution; do not treat diagnostic scratch or candidate reports as authority.
- Separate project credentials, cache provisioning and status publication.
- Verify failure, unavailable prerequisites, success and cleanup on the real agent.
- Publish statuses only after trusted identity/outcome validation; no automatic merge.

Same-UID sandboxing is defense in depth, not a VM-grade boundary. Use stronger
worker separation before accepting arbitrary external code. No Music jobs or
credentials are modified. See docs/qa/quality-gates.md and the Notion native
Android Quality Gates section for local workflow and operational documentation.

### Observed isolated baseline — 2026-12-17

The corrected R2 bootstrap passed both dependency seeding
and fresh offline Android validation.

| Measurement | Seed | Offline |
| --- | --- | --- |
| Gradle duration | 2m 34s | 2m 18s |
| Tasks executed | 84/84 | 84/84 |
| JVM tests | 28/28 | 28/28 |
| Service memory peak | 4.1G | 3.9G |
| Service swap | 0 | 0 |

Offline Python checks: 9 report tests and 11 hook-policy tests.
Gitleaks, Android Lint, both APK assemblies and APK ZIP structure
validation passed. Cache inventory remained unchanged.
Both temporary services were cleaned up successfully.

The diagnostic validated the previously integrated source
7284a7a550872bf88f039a3d0581d9afdf65d1a6, not this subsequent
infrastructure/documentation candidate as an Android source tree.

The diagnostic worker's Git diff check is not an MR-versus-target
change gate. A trusted MR execution policy, bounded artifact
transport, authorization and external status publication remain
necessary before remote CI activation.

The SDK XML version warning and Gradle deprecation warnings
remain deferred for toolchain review. The read-only dependency
cache is an incubating Gradle feature.

No physical-device tests, live API validation, release signing
or publication were performed.

## WU1.7C.3A — Owner-only offline MR pilot (not deployed)

MR !9 integrated at 02d9107d305e86bac89db943f691d72c10b9dbae; the accepted diagnostic tree and source
branch were preserved. The bounded collector was replayed against the
archived real R2 APKs, JUnit and lint output without rebuilding.

The pilot is a manual controller-owned Inline Pipeline reference
(`ordinary-pilot.groovy`), not Multibranch activation. Only an authenticated
owner with permission to build this exact job may authorize its exact
MR IID, source SHA, target SHA and source tree. The owner ID is trusted
controller configuration, never a build parameter. Author identity alone
is not approval. Require fresh same-project, open non-draft MR metadata;
reject forks, other authors, protected targets and divergent targets.

The trusted coordinator fetches only the fixed GitLab project and MR head
plus develop into a fresh bare object store. It compares all identities,
requires target ancestry, checks the real diff against target and makes a
bounded bundle. Initial text-only scope is app/src ordinary code/resources
and Markdown docs/ODD, regular non-executable changed files, <=1000 changed
lines. Toolchain, wrapper, CI policy, binary assets, links and out-of-scope
changes require separate review/bootstrap. This is a conservative pilot
policy, not a permanent limit on product development.

Only offline execution is supported: no candidate-defined orchestration,
wrapper, seed, backend access, signing or external credentials. The launcher
retains the previously exercised systemd/Bubblewrap limits. Host config
(outside SCM) must provide canonical sdk/jdk/gradle/cache/output_root paths,
existing shared lock paths and cache_manifest_sha256 pinned from the accepted
cache. No personal cache or Music cache. The runner verifies the inventory
before and after execution and confirms cleanup before reading scratch.
Logs are private and capped at 16 MiB. The collector opens only allowed
regular files using directory FDs and NOFOLLOW, rejects links and unexpected
entries, limits individual/total sizes (192 MiB total), independently parses
JUnit/lint and checks APK ZIP structure and CRC with expanded-size bounds.
A new private artifact directory and manifest are written; scratch is removed
on success. Failed scratch may require owner cleanup. Disk scratch itself
has no filesystem quota. This is defense in depth for reviewed candidates,
not execution authority for arbitrary or hostile MRs.

The coordinator returns DIAGNOSTIC_PASS only; status_authorized and
merge_authorized are false. The Inline Pipeline re-fetches MR and develop
metadata before its diagnostic success. Public read API/fetch availability,
Jenkins ACL, trusted deployment identity, Groovy syntax and actual red/green
runtime remain to be verified. No GitLab status writer, required check,
webhook, automatic Multibranch execution or release has been activated.

Local tools/validate now runs 19 contract tests and 8 coordinator tests in
addition to the 20 existing Python tests and Android JVM suite; hook evidence
requires both new logs. Synthetic fixtures test actual Git diffs, stale/invalid
identities, sensitive scope, malformed or linked artifacts, cache integrity,
lock contention, log bounds and timeout. These tests are not a live CI run.

## WU1.7C.3B — Pilot deployment preparation

MR !10's original candidate passed 28 JVM and 47 Python tests; the
archived baseline collector replay verified 13 files (15,543,008 bytes).
The deployment refinement aligns the offline worker with all 47 Python
checks (the additional logs are included in validator-tests.txt) and
records its diagnostic receipt only after scratch cleanup. The pipeline
checks controller-pinned hashes for its trusted deployment manifest and
host config before candidate preparation. These are owner-managed pins,
not signatures or protection from a compromised same-UID host.

Deploy only reviewed integrated code into a private, versioned directory
outside SCM. Install an inline Pilot under DevDigi-InkScroller-CI with
Jenkins disabled and a second INK_CI_ENABLED=NO interlock. No triggers,
credentials, statuses or release configuration. Validate the actual inline
script with Jenkins declarative-linter and read back the stored definition.
Inspect effective access policy before a separate enablement decision;
known-user or synthetic ACL probes alone do not prove exclusive access.

The initial cache is the existing accepted InkScroller-only inventory;
verify it, pin its current manifest and reuse the recorded shared locks.
Do not reseed or compile in this deployment-preparation step. The ordinary
local gate still validates the revised source. Actual isolated positive and
negative MR runs, permission acceptance and remote CI remain pending.

## WU1.7C.3C — Manual pilot acceptance

MR !10 integrated with the reviewed tree preserved. The private deployment,
cache identity, declarative linter and disabled inline job readback passed.
The first ACL observation failed because ACL.ANONYMOUS2 was unavailable;
a Spring Security authentication-based read-only probe recovered observation.
The observed private realm and project matrix grant only the owner administrative
access, with no build/configure permission for the recovery account or generic
and anonymous principals. This is scoped to the observed configuration, not a
claim against compromised administrators or future ACL changes.

The pilot is enabled temporarily only after owner approval and fresh readback.
Use a same-project documentation MR with exact reviewed source/target/tree.
First reject a mismatched source SHA, then validate the exact candidate offline.
Verify actual completed Jenkins build results and private evidence, including
cache integrity and cleanup. Restore the disabled job and interlock afterwards.
Identity rejection is distinct from a genuine failing Android build; the latter
remains a separate acceptance case. No status publication, automatic merge,
webhook, release or arbitrary external MR execution is authorized here.

## WU1.7C — Manual pilot closeout (2026-12-17)

The deployed trusted runner is based on integrated commit
`a729386294918c229ebe857ddb237d1160520fd0`. All three owner-authorized
manual acceptance cases passed their expected outcome.

| Pilot build | Candidate | Jenkins result | Observed duration | Acceptance |
| --- | --- | --- | --- | --- |
| #1 | MR !11, intentionally wrong source SHA | FAILURE | 20.2 s | Identity rejected before compilation |
| #2 | MR !11, exact reviewed source | SUCCESS | 168.1 s | Offline Android validation, private artifacts and cleanup |
| #3 | MR !12, isolated failing JUnit fixture | FAILURE | 213.8 s | Actual JVM task failure, verified in JUnit XML |

Positive source: `2a6b996050e4928a1e1f7e439382f7560941babe`.
Positive tree: `ebb5c995121fa6071256e9c0552fd1dc72de3011`.
Negative fixture source: `f78a14ff195a3c651d1813dc4eb28180d59cf550`.
Negative fixture tree: `260853cba8c08c453678cec091a5ef166fe72db5`.
MR !12 was closed without merge; its branch is retained for traceability
and must never be merged. Its one-time pre-push exception was explicitly
owner-authorized for the synthetic negative control; normal hooks remain.
The failed task was `:app:testDevDebugUnitTest`; the report identified
`CiFailureFixtureTest.intentionalFailure` with the expected assertion marker.

The first activation attempt stopped between armed and enabled readback;
its exact cause was not established. R1 recovered without duplicate builds.
After acceptance the job was restored disabled with INK_CI_ENABLED=NO.
No external status publication, automated discovery, required check, merge
or release authority is granted by the diagnostic receipts.

This closeout records historical evidence against the exact earlier candidate
and does not transfer its Jenkins success to this documentation revision.
The ordinary local gate remains required for publication of this revision.
WU1.7D must separately establish trusted status authority and Multibranch
execution, verify exact source/target binding and distinguish candidate
failures from operational failures. Do not reopen !12 to test status delivery.

## WU1.7D.1 — External status authority contract (not deployed)

WU1.7C closed in develop at 56f5459d9567d93b90fc35ac7a82606379f39cce;
MR !11 integrated, !12 closed without merge and main preserved. The manual
pilot remains disabled. No historical diagnostic receipt grants external
status authority. The installed pilot is unchanged by this work unit.

`ci/jenkins/status_contract.py` provides a pure policy and fixed-project
GitLab transport, with synthetic fixtures only. Use context
`jenkins/inkscroller-mr-gate` and the controller-owned Multibranch MR job.
An explicit note authored by the owner binds project, IID, source, target
and tree; the note ID, ref, build number, exact Jenkins job/URL and a separate
publisher identity must also be bound to the retained attempt. Fetch the
note by exact MR and note ID; edits/deletion, new commits, stale target,
forks and drafts fail closed. Candidate source and author are not approval.

Initial state is running; terminal success requires independently observed
finished Jenkins SUCCESS and the complete controller-verified evidence
contract. A verified Android failure maps to failed; operational failures,
timeouts or aborted runs must not be reported as a successful candidate.
Unclassified terminal non-success maps to canceled. The first operational
acceptance must prove JUnit failure classification; compile/lint classification
is not established by these fixtures. No status is merge authority by itself.

The reader reconciles complete bounded status inventories with a
pipeline-filtered query (the API need not return pipeline_id in each status).
The first attempt requires no competing pipeline for that source/ref; terminal
writes bind the exact current external pipeline/job and publisher. No blind
POST retry; uncertain outcomes require read-only reconciliation. The future
controller must serialize writes, persist the attempt and prevent replay,
perform fresh authorization before and after each transition, authenticate
completed-build records and validate real evidence outside candidate scratch.
The current module cannot establish those facts from arbitrary JSON and must
not be exposed as an operational CLI. Explicit retry/reconciliation of existing
pipelines is pending before general activation.

GitLab statuses are commit-scoped, not target-scoped merge authorizations.
A target change after a status write requires invalidation/revalidation;
check the current target again before merge. No automatic merge or required
pipeline gate until operational acceptance. Controller integration, trusted
transport of build/evidence identity, and credential custody remain pending.
Prefer a dedicated InkScroller project service account with minimum supported
role and bounded token lifetime; verify plan/availability and actual permissions
before creating or binding anything. Never reuse Music or an owner-wide token
in candidate execution. No new credential, GitLab settings, native CI runner,
webhook, pipeline status, Jenkins job or release is created by this unit.

The 26 new fixture tests are included in the local quality gate and the
future deployed worker, giving 73 Python + 28 Android JVM checks. The current
installed pilot still runs its reviewed 47 Python checks. Reuse the sealed
InkScroller dependency cache; no dependency or product source changes.

## WU1.7D.2A — Durable status lifecycle (candidate, not deployed)

MR !13 integrated at `3456b10802b64a1f566f7ede1c3becd9c61a62a7`; reviewed source/tree, branch
and main preserved. D.1 passed 28 JVM and 73 Python local tests, including
26 status contract fixtures. Reuse that acceptance; do not rebuild D.1.

The controller-side `status_coordinator.py` separates intent, POST and readback.
It holds a nonblocking project lock and atomically persists a private journal
with fsync before each POST. A journal is keyed by project/source/ref, with
MR identity, exact binding, attempt ordering, job/pipeline, planned transition
and terminal controller proof digest. It refuses to adopt unknown external
jobs or a conflicting MR lineage. Journal files are bounded and private;
this is not protection against a compromised controller UID.

First attempt requires no existing external pipeline. Retry is explicit,
requires a prior observed terminal attempt, a new owner approval note and
higher exact build number, and uses the retained pipeline ID. Readback must
show a distinct new job and unchanged terminal history. Never retry an
ambiguous POST: restart recovery performs only authenticated reads and
accepts only an exact observed result. A missing or inconsistent result,
revoked authorization or changed proof blocks further publication; unresolved
intents require a separately reviewed operational reconciliation procedure.
An incomplete successful-build proof does not authorize success and leaves
that attempt blocked pending operational resolution. No automatic cancel,
new pipeline or status rewrite is inferred from incomplete evidence.

The coordinator's reader, publisher and authority are trusted interfaces.
The deployment must bind them to authenticated GitLab identities and actual
Jenkins controller records, independent of candidate SCM, and read the
completed build outside its own execution. A private agent receipt or
candidate JSON is not a controller attestation. Synthetic tests exercise
serialization, persistence, uncertain responses, retries, revocation,
competing identities and success/failure/cancellation. Actual GitLab retry
and readback behavior, controller/evidence adapter, terminal failure receipt,
credential custody, Multibranch and real red/green acceptance are pending.
No CLI, live status POST, deployment, dependency seed or policy changes.

The future worker and local gate include the 29 new tests (102 Python plus
28 JVM total at this checkpoint). The existing installed pilot is untouched.
WU1.7F remains planned after D/E under INK-275; its roadmap patch is separate
and no formatting, history scanning or hook hardening is implemented here.

## WU1.7D.2B — Controller observation and evidence replay (not deployed)

MR !14 integrated at `2b34374fe3ac7c034e586a66170ee6e64bd11139`; source/tree and branch preserved.
D.2A local validation: 28 JVM + 102 Python, with 29 coordinator fixtures.

The future runner retains a bounded JVM-failure receipt only after an actual
nonzero service exit and verified service cleanup, input and cache integrity.
Require Gradle's failed JVM task and build failure, exact bounded JUnit XML
inventory with consistent counts, at least one failure/error and no skipped
cases. Read no symlink, hardlink or special file; ignore Gradle binary report
directory without traversal. Preserve failed scratch privately. Failure to
classify remains operational; no false success or automatic retry.

The retained positive artifact collector replays the manifest, JUnit, lint
and APK ZIP checks, and checks Gitleaks, expected Python suites and ordinary
Gradle tasks. The failure verifier replays the failure manifest and XML.
Historical positive/negative pilot artifacts were replayed locally without
rebuilding; historical results never authorize status publication.

`controller_authority.py` provides a fixed-URL authenticated read-only Jenkins
adapter and exact enrollment (MR binding, queue ID, timestamp and deployment
pin). Its private controller root is NOT the agent scratch or checkout. Require
trusted enrollment before execution, then authenticated intake of the sealed
runner evidence, receipt hash and manifest hash; verify actual completed build
and re-read after independent evidence validation. Success without complete
proof is blocked. Only JUnit candidate failure is classified by this unit;
compile/lint failures remain unclassified. Read tokens are injected by trusted
orchestration only; no token provision or binding in this candidate.

The reader and replay logic do not establish provenance of arbitrary JSON.
Actual enrollment creation, authenticated bounded transport/intake, controller
execution, live API readback, lifecycle reconciliation and status publication
remain pending. No CLI, credentials, deployment, Jenkins or GitLab settings
changes. Existing manual pilot is untouched. No historical receipt is promoted.
18 synthetic controller tests extend the local gate and future worker: 120
Python + 28 JVM. Keep 900-second reuse and WU1.7F planned after D/E.

## WU1.7D.2C — Enrollment and authenticated intake contract (not deployed)

MR !15 integrated at `bbc8111f5a13d979074bd1d85dc9bcde4d2271d1`; source/tree and branch preserved.
D.2B local validation: 28 JVM + 120 Python, including 18 authority fixtures.
Historical replay verified 13 positive files / 28 passing JVM tests and
6 negative files / 29 JVM tests with one intentional failure. Historical
artifacts grant no external status authority; do not rebuild or replay again.

The controller-owned enrollment function reads the actual running build via
the existing fixed reader, binds exact MR identity, queue ID, timestamp and
deployment pin and durably records it before dispatch. The caller must first
verify owner authorization and the trusted job. Never enroll from candidate JSON.

The transport contract uses a bounded ZIP_STORED envelope and HMAC-SHA256
under a unique 32-byte ephemeral key per enrolled attempt. Bind the MAC to
exact enrollment, result kind and complete archive bytes. Authenticate before
parsing; reject paths outside the fixed receipt/artifact inventory, duplicates,
links, compression, oversize entries and mismatched manifests. The exporter
replays only retained receipt/artifacts after trusted service cleanup. No
scratch, SCM checkout, credentials or arbitrary files are exported. Independent
controller replay is required before accepting the private retained evidence.
The envelope is capped at 200 MiB; currently buffered in memory, not streamed.

Intake claims an enrolled attempt exactly once, writes bounded private files,
revalidates build/enrollment, then retains the receipt and artifacts before
publishing its local intake record. An interrupted or invalid authenticated
intake stays blocked for explicit operational reconciliation; no implicit retry.
A running build may submit evidence, but only completed Jenkins readback can
confer a verified outcome via ControllerAuthority. The MAC authenticates the
trusted wrapper possessing the key, not arbitrary candidate code or a compromised
agent UID. It does not replace authenticated Jenkins transport or independent
controller authority. The deployment must generate and deliver unique keys
outside the sandbox, keep them out of SCM, logs, arguments and candidate env,
and retire them after the attempt. No real key generation/custody or delivery
channel, CLI, Jenkins deployment, external status or credential binding here.

18 new synthetic tests cover enrollment, positive and JVM-negative intake,
tampering, replay/cross-attempt, interrupted claims, outcome mismatch, archive
bounds, compression, duplicate and unsafe entries. Local/future worker gate:
138 Python + 28 JVM. Current manual pilot untouched. Next: controller/agent
transport wiring, non-operational Multibranch setup and actual readback,
then authorized status acceptance. WU1.7F remains planned after D/E.

## WU1.7D.2E — Bounded authenticated evidence transport (candidate, not deployed)

MR !16 baseline: `eaa0de1101db1d119eb0547d0d8fd91d5ed3be76`.
Synthetic R3R transferred 1 KiB, 64 KiB and 1 MiB with matching SHA-256;
SYNTHETIC exercised positive and JVM-negative authenticated intake with
FakeReader, and BOUNDS transferred 16 MiB + 257 bytes in 17 blocks. The
HMAC length check accepted 200 MiB and rejected zero and 200 MiB + 1 byte.
The full 200 MiB live ZIP transfer and intake have not been tested.
Network congestion during an unrelated rsync transfer was investigated;
no Jenkins configuration change was needed to recover the basic transport.

`evidence_transport.py` stages canonical Base64 blocks (1 MiB decoded)
with a bounded versioned plan published last, whole and per-block SHA-256
and the existing enrollment-bound HMAC. `evidence-transport.groovy` is a
controller-owned helper, not a Jenkinsfile. It validates sizes and order,
reconstructs an exclusive private file and checks an independent readback.
The receiver invokes the existing authenticated intake, never granting
status authority from a transport hash or manifest. Plan/key/paths are
handled only by a separately trusted caller; no secrets are logged or
persisted by these helpers. Incomplete staging is not automatically retried.
The RPC length precheck assumes immutable private staging; it is not a
hard allocation bound against malicious same-UID mutation. Controller
reconstruction uses bounded blocks; Python export and intake still buffer
whole envelopes. Caller-owned deadline, attempt-specific key generation,
delivery, cleanup, deployment pins, isolation, fresh authorization and real
build observation remain necessary before operational wiring. No pilot
activation, Multibranch, GitLab status writes or credentials in this unit.

12 additional transport fixtures extend the future worker and local gate to
150 Python + 28 Android JVM checks. A full local quality gate is required
before publication; historical build results do not authorize this candidate.

## WU1.7D.3 — Automatic ordinary CI, human merge review (candidate, not deployed)

MR !17 integrated at `6c678060c9b8f4e8e7294c353c754c221e6f04e6`;
source `25b018e2969e77900480fe7b8efae3fa48b4066e`, tree
`c2940533d9a7f184c40102a2cab2611b2fb084e1`, branch and main preserved.
D.2E passed 150 Python + 28 JVM, offline lint and debug assembly, plus
synthetic transport probes. No operational CI authority was activated.

Owner decision supersedes the earlier special-note model for future ordinary
CI: eligible MR open/update events should schedule checks automatically.
No manually typed hashes, approval comment or GitLab Approve prerequisite
for running tests or reporting their outcome. `bind_discovered()` derives
identity from fresh trusted MR/branch observations and fetched Git objects,
checks exact selected job/build/URL/agent and existing diff scope. Initially
only owner-authored, same-project, open non-draft MRs targeting develop with
an up-to-date supported source tree are eligible. Forks, unknown authors,
sensitive paths, unsupported topology and stale observations fail closed.
The real dispatcher must enforce source-branch ownership/write policy and
trusted fetch/ACL/isolation before enabling automatic execution. The old
manual diagnostic pilot remains disabled and unchanged.

The status reader no longer fetches owner notes. Binding schema 2 removes
note_id and binds exact source/target/tree, MR, build and separate publisher.
Enrollment still pins actual queue ID, timestamp and deployment. Journal
schema 2 refuses legacy journals without automatic migration or adoption;
retain them for explicit reconciliation. New attempts need increasing build
numbers and explicit controller retry decisions, never blind POST retries.
Fresh eligibility is checked before and after each transition. Candidate
code cannot select its own runtime, publish statuses or authorize merge.

The non-operational Attempt reference creates exclusive enrollment, plans
running without POST, generates a unique 32-byte key for one trusted bridge,
checks eligibility and enrollment again, then calls the existing intake.
No key is persisted here; dropping Python references is not zeroization.
Interrupted attempts remain blocked. Completed proof maps to success,
verified JVM failure to failed, and unclassified failure/abort to canceled.
Existing Coordinator is exercised only with synthetic readers/publisher.
Actual trusted delivery, RPC deadlines, resource caps, staging immutability,
key retirement and full 200 MiB live intake remain unverified.

Merge review is independent: use GitLab Approve, required approvals when
supported by the actual plan, pipeline success and protected branches.
If the tier has only optional approval, owner review is a procedure, not
an enforced approval rule; do not claim a native hard gate. A new source
must be retested; a changed target needs fresh validation and prevention
of stale-green merge, not automatic inheritance of an old commit status.
Current ancestry policy requires rebase for divergent targets. Verify
GitLab external status visibility/merge enforcement before enabling any
required check. No automatic merge or release authorization is introduced.

`multibranch-plan.json` describes desired automatic events and disabled
current configuration, not Jenkins XML. No job creation, indexing, webhook,
credential binding, status publication, GitLab settings or PROD mutation.
176 Python + 28 JVM are the planned local/future-worker inventory: 24 new
orchestration fixtures and two additional contract/coordinator regressions.
Full local quality gate and real red/green/canceled acceptance remain pending.

### WU1.7D.4 — Trusted runner/export adapter and detached Jenkins configuration

The accepted automatic-CI contract is retained. The trusted agent bridge calls
`ordinary_runner.execute` with an exclusive output observer and no evidence key;
a typed JVM failure is returned only after the existing verified failure capture.
Only after the runner returns does the separate export stage receive the ephemeral
key. Existing evidence replay, HMAC, block transport and intake remain authoritative.
The bridge is not a CLI or a protection against a compromised agent UID. Trusted
callers must pin code/config, authenticate runtime and enrollment, enforce an RPC
and process deadline, protect private immutable staging, retire keys and clean up.
Operational failure without verified JVM evidence must not become a candidate failure.

The detached Jenkins test selects same-project MR HEAD, excludes branch/tag/fork
discovery, disables plugin status notifications and hook registration, and uses
an inert sandboxed inline definition. It does not create, save, scan or schedule
any job. `multibranch-disabled-inline.groovy` always fails closed, allocates no agent
and contains no checkout or credential binding. Future configuration requires its
own reviewed deployment, trusted runtime adapter and activation authorization.
The test does not prove live discovery, callback execution or suppression of actual
remote status writes. No real credentials are read or used for these tests.

For merge freshness, the proposed GitLab setting is merge commit with semi-linear
history, automatic rebase at merge disabled, and required successful pipelines
(no skipped-pipeline exception). This preserves merge commits and requires an
up-to-date source. Acceptance must prove external status authority, stale-green
blocking and native approval availability; do not change GitLab settings yet.

10 additional bridge fixtures extend the gate to 186 Python + 28 Android JVM checks.

### WU1.7D.4 — Operational dispatcher and completed-build observer candidate

The accepted transport probe !21 demonstrated real external GitLab running and
canceled transitions on one dedicated-publisher job/pipeline, without tests or
merge authority. Native GitLab runners and Auto DevOps are disabled; the CI
feature is private to allow external pipeline inventory. The Jenkins reader uses
the authenticated internal Docker bridge, preserving the configured public build
URL in status records. No reader token is sent to the public 403 route.

The operational candidate uses a private Jenkins controller spool and a single
trusted host Python service (Docker access is an existing root-equivalent trust
boundary). No new network listener, webhook secret or agent publisher token.
The reviewed controller inline definition registers the real MR job/build,
queue ID and timestamp, uses fresh GitLab refs and the exact offline scope,
then calls the existing isolated runner. The host enrolls and publishes running
through the durable Coordinator before dispatch. The agent has no evidence key
until the runner returns. After result readiness, one 32-byte key is generated
in host memory, delivered through private controller/agent files, and retired.
Existing FilePath block transport, HMAC intake and independent evidence replay
are reused. The host observes completed Jenkins results separately; only a
verified success becomes green, a verified JVM failure red, and other completed
non-success canceled. Uncertain API intents are reconciled via GET only.

Deployment is separate: pin exact code/config, create private controller and
agent spool roots, verify Docker UID/ACL, render the reviewed inline template
with the transport class and fixed paths, approve only the exact trusted script
(not blanket sandbox signatures), start the host service, verify discovery and
activate only for bounded acceptance. Never execute an MR Jenkinsfile. The
controller spool is trusted; same-UID compromise is outside this boundary.

Initial acceptance is restricted to same-project owner-authored non-draft MR
HEAD with fresh develop ancestry and approved path scope. The dispatcher selects
fresh candidate refs at registration, not webhook-provided object identity. A
same-SHA repeat is blocked; stale/closed/changed-target attempts or incomplete
success remain fail-closed for reconciliation rather than granting merge authority.
No automatic stale-status invalidation or retention/reaper policy yet. Bound
controller spool to 128 attempts; actual RPC deadlines, full evidence transfer,
restart/cancellation cleanup and effective ACL require operational acceptance.
Native mandatory approval and required pipeline/merge freshness remain separate.
No changes to installed jobs, tokens, production or release authority by this MR.

18 new synthetic runtime/agent/spool tests extend the gate to 204 Python and 28
Android JVM checks. A detached Groovy syntax compile is not execution or CPS
acceptance. The original manual Pilot remains disabled and unchanged.
