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

The last supplied journal snapshot for MR !28 build #1 reports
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
