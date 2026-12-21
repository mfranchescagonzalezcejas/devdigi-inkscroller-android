# WU1.7 — ordinary development quality gates

## Historical operational acceptance — WU1.8

The owner-accepted closeout is on develop baseline
`dabefab2029c86a1d8398347b2f4d0002368072e`: MR !30 is integrated and its
external pipeline #3223422273 passed. The sealed Maintenance-MR-30 #1 proof
records 227 Python tests and 28 JVM tests; no accepted build was repeated.
The v2 dispatcher is deployed and verified persistent after restart. GitLab
MR !28 is terminal `canceled`, while Jenkins build #1 retains its original
`FAILURE`. The Jenkins item was initially restored enabled; after final
SCM-indexing `SUCCESS`, the later owner readback confirmed `disabled=true`,
`building=false`, and `queued=false`. Historical MR jobs/builds remain
preserved; the configured historical-IID filter excludes MR IIDs 1–30 from
discovery.

The ordinary pipeline must stay green, human review remains manual, and
automatic merges are prohibited. The sections below are historical WU1.7C–D
planning/acceptance snapshots. Mandatory Spotless/ktlint, native GitLab approval
enforcement, and automatic pruning are deferred technical follow-ups for
INK-276; this closeout does not implement them or claim that a native approval
rule is currently enforced.

## Current integration checkpoint

MR !32 is integrated at `a4233f92557af7a024843b12f1bb6dbe99c6e7cc`.
The previous MR !30 acceptance remains historical evidence.
MR !31 requires its own ordinary green pipeline and manual review.
See [CI finalization](ci-finalization.md) for the current runtime checkpoint.

## Local entry point

Run `tools/validate` on an owner-reviewed, clean or fully staged source candidate.
Default mode uses the cached Gradle toolchain and dependencies. For an explicitly
approved dependency-resolution run, use `tools/validate --resolve-dependencies`.
Neither mode configures or contacts the InkScroller backend by design. Do not run
unreviewed candidate code on a personal development machine.

| Gate | Ordinary validation |
| --- | --- |
| Source identity | HEAD, local develop merge base and staged tree recorded |
| Change hygiene | Git diff whitespace check against merge base |
| Secret scanning | Gitleaks scan of tracked source archive, redacted output |
| Validator correctness | Nine synthetic Python report-parser tests |
| Build | DEV AAR metadata and debug APK assembly |
| JVM | DEV JVM suite, fresh test task, no failures/errors/skips; minimum 28 |
| Static analysis | DEV Android Lint; existing policy, no new formatter |
| Device test compilation | DEV Android test APK assembly only |
| Evidence | Private logs, JVM reports, available lint reports, both APKs and checksums |

A successful ordinary gate does not establish a fresh device test, real backend
availability, STAGING/PRO readiness, release signing or production acceptance.
Checksums detect accidental changes; they are not signatures or trusted attestations.
The local gate is not hermetic: it uses the host SDK/JDK, Gradle cache and local
configuration. Existing Gradle deprecation warnings remain for toolchain review.
The scan covers the archived tracked snapshot, not Git history or ignored files.

The opt-in live health test must not be required by ordinary CI. Connected tests,
manual visual/accessibility review and real DEV health are separate procedures.
Keep the two temporary DesignSystemPreview scroll tests until real feature tests
replace their coverage. No repetitive manual preview validation is required for
non-UI changes.

## Historical Jenkins adoption plan (pre-WU1.8)

The following adoption notes describe the pre-WU1.8 state and are retained as
history. Use the current integration checkpoint and CI finalization record.

Reuse the controller/agent architecture from DevDigi Music, not its release
promotion or signing implementation. GitLab is authoritative; GitHub is a mirror.
The native Android project ID is 90401187. Before enabling Jenkins:

- Inspect the active controller and worker isolation, SDK/JDK, cache and credentials.
- Controller-owned orchestration must bind authorized project, MR and exact SHA/tree.
- Candidate-controlled code is not an authorization boundary. Do not run arbitrary
  forks or MR Jenkinsfiles on the controller or privileged personal agent.
- Use an isolated worker with no signing keys, host home, Docker socket, production
  credentials or status-publishing token. Provision dependency/toolchain access
  explicitly. Local validator success alone cannot establish CI trust.
- Publish commit status from trusted orchestration only after validating identity
  and outcome; keep failures and unavailable prerequisites distinct.
- Keep evidence private; public source visibility is not public artifact authority.
- Start with ordinary DEV build/test/lint, no release job, no production requests,
  no automatic merge. Verify red/green behavior before enforcing a required check.

Formatting tools, additional static analysis, coverage gates, dependency automation,
trusted release authority, infrastructure changes and remote status enforcement
are deferred. WU1.7A/B establishes the local contract and implementation only.

## Initial local validation — 2026-12-17

The staged candidate passed the ordinary offline quality
gate on the owner's development machine.

Android JVM tests: 28/28.
Validator synthetic tests: 9/9.
DEV build, lint and instrumentation APK assembly: PASS.
Private evidence checksums: PASS.

Gradle completed in 7 seconds using incremental execution.
This observation is not a clean-build benchmark.

No device tests, backend requests, releases or Jenkins
deployment were performed by the ordinary gate.

## Local Git hooks

Lefthook is optional per clone. Run `lefthook validate` then `lefthook install`
only after checking existing hooks and core.hooksPath. No GGA, CodeRabbit,
AI subscription, autofix, coverage or connected test is required.

- pre-commit: staged whitespace and Gitleaks checks.
- commit-msg: Conventional Commits (including standard Git revert messages).
- pre-push: single checked-out, clean, committed non-protected branch, same
  local/remote ref; no tags, deletions or multi-ref pushes through this hook.
- Run `tools/validate` before commit on a fully staged candidate if desired.
  The hook may reuse only the latest local attempt, no older fallback, for
  15 minutes after a successful result. Require identical tree and merge base,
  selected host configuration fingerprint before/after, and verified evidence
  manifest including APKs and JVM XML. Documentation changes also change tree.
  Otherwise execute the full ordinary gate again. Explicit dependency resolution
  remains manual; a failed offline run blocks push.
- The fingerprint covers selected environment variables, local.properties,
  Gradle user properties/init scripts, local scanner config and executable
  paths/metadata. It does not cover every SDK/cache/host byte. This is a local
  optimization for owner-reviewed candidates, not a hermetic attestation.
  Do not run concurrent validation/build operations in one checkout.
- Jenkins must independently validate the exact candidate. Hooks can be bypassed
  by Git and do not enforce server policy. Staged/snapshot secret scans are not
  full Git history scans. Remote tag/release policy remains separate.

## Local hook acceptance and CI baseline

MR !8 integrated at 7284a7a550872bf88f039a3d0581d9afdf65d1a6.
Lefthook 2.1.10: pre-commit, commit-msg, negative checks and actual
pre-push evidence reuse passed. 28 JVM, 9 report and 11 hook-policy tests
passed in the preceding validation. No duplicate Gradle execution on push.

The first isolated CI baseline uses the same ordinary DEV tasks with an
independently selected Gradle executable, a fresh workspace and a read-only
project-specific dependency cache. It does not reuse local hook evidence.
See [CI](../ci.md) for diagnostic boundaries. Remote CI is not deployed yet.

## CI pilot validation

The local gate additionally executes the 27 synthetic CI contract/coordinator
tests and Bash syntax checks. The local evidence reuse contract requires both
new test logs. The owner-only offline MR pilot is documented in [CI](../ci.md);
no Jenkins job or GitLab status authority is deployed yet.

The refined pilot runs all 47 Python checks offline before the DEV Gradle tasks.
Jenkins enablement remains a separate owner acceptance.

WU1.7D.1 adds 26 synthetic status-policy/transport tests and requires their log
for local evidence reuse. They do not prove live status publication or grant
merge authority. See [CI](../ci.md).

WU1.7D.2A adds 29 synthetic status-coordinator tests and their evidence log.
The controller journal and injected authority interfaces do not grant live
status permission; see [CI](../ci.md). Existing local evidence reuse stays
at 900 seconds. WU1.7F remains planned after D/E, not implemented.

WU1.7D.2B adds 18 controller observation/evidence replay tests. Local receipts
remain non-authoritative; the future independent CI requires trusted intake.
See [CI](../ci.md). No change to the 900-second reuse or WU1.7F plan.

WU1.7D.2C adds 18 authenticated-intake fixtures; local evidence reuse remains
900 seconds. No actual credential, status or trusted deployment is activated.
See [CI](../ci.md).

WU1.7D.2E candidate adds 12 transport fixtures to the local/future-worker
Python gate (150 Python + 28 JVM); no live status or deployment authority.

WU1.7D.3 separates automatic eligible CI from native human merge review.
Future/local gate: 176 Python + 28 JVM. No live authority or settings changed.

WU1.7D.4 adds 10 synthetic runner/export bridge tests (186 Python + 28 JVM).
No actual Multibranch, status publication or operational bridge is enabled.

WU1.7D.4 operational runtime candidate: 18 new synthetic host/agent/spool tests,
204 Python + 28 Android JVM. Independent completed-build evidence replay and
native live transport remain required; no status authority from local receipts.
