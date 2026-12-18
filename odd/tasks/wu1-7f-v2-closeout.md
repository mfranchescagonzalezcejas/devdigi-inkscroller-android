# WU1.7F / WU1.8 v2 closeout
Objective: finish the owner-authorized INK-275 CI closeout while preserving accepted evidence and leaving INK-276's real follow-ups explicit.
Branch: `feat/275-ci-hardening` remains preserved; the temporary canary is based on `develop`. Delivery: canary MR only, never merge. Runner: trusted Jenkins v2 Multibranch and the offline ordinary runner.

## Specs

### S1 — Process identity and service lifecycle

> “Diagnostica y corrige la comprobación de identidad del proceso. Conserva las garantías de seguridad y verifica la persistencia, el reinicio del servicio y la reconexión independiente.”

Acceptance: verify the current process identity using `/proc/<pid>/status`, `/proc/<pid>` ownership, exact executable arguments, lock ownership by MainPID, and stable systemd PID/InvocationID. Reconcile systemd and runtime state before any further restart. Preserve the enabled service, root-owned unit, runtime UID, security properties, and existing lock/credential boundaries.

### S2 — Real v2 SCM, security, and retention acceptance

> “Completa la verificación real de vinculación SCM v2, seguridad y retención, y activa el CI ordinario únicamente cuando sus controles técnicos estén comprobados. Reutiliza las pruebas y evidencias aceptadas; crea una prueba nueva solo cuando sea necesaria para verificar el comportamiento v2.”

Acceptance: use one minimal docs-only canary MR from the current `develop` target to exercise the real non-draft MR indexing path, build-start `SCMRevisionAction`, trusted source/target binding, dispatch, completed-build observation, retention, and independent readback. Do not repeat the already accepted maintenance pipeline or create another Android build except as part of this new v2-specific acceptance. Do not enable ordinary CI unless all technical interlocks pass.

### S3 — WU1.8 and INK-276

> “Revisa los criterios de WU1.8. Cierra INK-275 solo si todos sus criterios se cumplen y deja INK-276 preparado con los pendientes reales. No declares como comprobada la aprobación nativa obligatoria de GitLab ni la prueba real de target desactualizado sin evidencia.”

Acceptance: close INK-275 only with evidence for every criterion. Never claim native mandatory GitLab approval or a live stale-target test without direct evidence. Prepare INK-276 only with the verified remaining functional work. Do not change issue state when Jira access or required evidence is unavailable.

### S4 — Constraints

> “No repetir builds aceptados ni renovar credenciales. No modificar DevDigi Music ni PROD. No realizar releases ni merges automáticos de futuros MR. No borrar evidencias ni imprimir secretos. No relajar protecciones para conseguir un resultado verde. Si una operación queda incierta, inspecciona su estado antes de cualquier reintento.”

Acceptance: preserve all accepted builds, tokens, branches, commits, and evidence; do not touch Music or PROD, publish releases, weaken protections, merge the canary, or retry uncertain mutations without readback. Do not record private host paths, credentials, or account details in repository artifacts.

## Tasks

- T1 — Reconcile v2 service identity, restart, independent credential/spool read, and host retention reserve. Route: inline/manual host probes. Status: partial; current service identity and post-restart readback pass, but the first immediate UID assertion failed without recording observed IDs, so its precise cause and a persistent checker correction remain unresolved.
- T2 — Create a minimal docs-only canary branch and non-draft MR targeting `develop`; run the actual v2 SCM-binding and retention acceptance. Route: inline. Status: branch `INK-275-wu17f-v2-canary`, commit `d4d9efc`, pushed; MR !26 is open and non-draft with auto-merge disabled. Jenkins filter is `^MR-26$`, credential reference is repaired, and orphan retention preserves old jobs. The corrected explicit index scan completed successfully but found the existing MR head unchanged, so it did not launch a new build. A minimal new docs-only MR revision is required to exercise the corrected binding.
- T3 — Assess canary result, security controls, retention, GitLab policy, and whether ordinary CI activation is justified. Route: inline. Status: pending T2.
- T4 — Reconcile WU1.8 and prepare INK-276 follow-ups; update Jira only if the issue becomes accessible and only close INK-275 if all criteria are evidenced. Route: inline. Status: pending; Jira API currently returns no visible issues for INK-275/INK-276.

## Log

- L1 — User requested continuation of WU1.7F/WU1.8 for INK-275, with accepted evidence reused, no accepted builds repeated, no credential rotation, no Music/PROD changes, no releases or automatic merges, no evidence deletion or secret disclosure, no protection weakening, and readback before retries. The local evidence location and internal host details are intentionally omitted from this repository record.
- L2 — User authorized a minimal canary branch and temporary MR solely to verify real v2 SCM binding and retention, explicitly without merge (“dale”).
- L3 — Reconciled deployed service: enabled/active, root-owned unit with expected digest; current process UID and exact command match, MainPID holds the runtime lock, and systemd InvocationID remains stable. The explicit restart returned successfully; the immediate post-restart UID assertion failed, while the subsequent independent process read showed all four UID values and proc-directory owner as 1000, exact command match, and lock held. Do not infer the original assertion's precise cause.
- L4 — After restart, the read-only runtime check passed credential metadata, empty attempt inventory, empty Jenkins controller spool, private same-filesystem archive root, and host/controller free-space reserve. Current GitLab read-only preflight passed protected-ref and merge/pipeline controls. Project approval API returned zero required approvals and no approval rules; this is not evidence of a native approval. Jira reads for INK-275 and INK-276 returned no visible issues. No live v2 canary, live stale-target test, or ordinary-CI activation has occurred.
- L5 — Next: create the authorized docs-only canary from current `develop`, verify each remote mutation by readback, and do not merge it.
- L6 — Started T2 after confirming the GitLab `develop` tip equals the accepted merge commit, the proposed canary branch is absent, and no open MR uses that source branch.
- L7 — Added a temporary docs-only canary marker and this closeout task record. `ci/jenkins/test_mr_contract.py` passed all 19 tests, including path-policy coverage; `git diff --check` passed. The required local pre-push gate passed for the new exact tree; no accepted pipeline was repeated.
- L8 — Pushed commit `d4d9efc51b0e93ec744bf9fb19a66fc34f85dff0` from current `develop` and opened MR !26. GitLab readback confirms source/target SHAs match, state is opened, `draft=false`, and `merge_when_pipeline_succeeds=false`; the MR pipelines list is empty. The accepted Jenkins audit shows Multibranch disabled with a fixture-only `MR-24` filter. A live v2 run therefore needs a temporary filter narrowed to MR !26 and explicit folder activation; ordinary discovery stays disabled.
- L9 — Jenkins Multibranch indexing can orphan or delete child jobs when a branch filter changes. Before any scan, read the current `GitLab-Multibranch` orphaned-item strategy and exact SCM head filter; preserve historical MR-23/MR-24 job history and keep ordinary MR discovery disabled.
- L10 — User readback confirms Multibranch disabled, UI filter `^MR-24$`, and no explicit Orphaned Item Strategy. Read-only Jenkins CLI, using a dynamically selected loopback-only port, authenticated as `merce` and read the job XML: effective `DefaultOrphanedItemStrategy` has `pruneDeadBranches=false`, `daysToKeep=-1`, `numToKeep=-1`, and `abortBuilds=false`. The exact installed `cloudbees-folder` 6.1107 source returns no orphaned items when pruning is false, preserving MR-23/MR-24 history; source: `https://github.com/jenkinsci/cloudbees-folder-plugin/blob/6.1107.v31f8955765c8/src/main/java/com/cloudbees/hudson/plugins/folder/computed/DefaultOrphanedItemStrategy.java`. No Jenkins change or scan has occurred. The original CLI port 18081 collision was avoided without inspecting or terminating its owner.
- L11 — Changed only the Multibranch MR filter from `^MR-24$` to `^MR-26$` while keeping the folder disabled. Jenkins CLI readback confirms the new filter, `disabled=true`, and unchanged effective no-prune/no-abort retention; GitLab still reports no MR pipeline. No scan or canary build has started.
- L12 — Enabled the narrowly filtered Multibranch canary; its indexing created MR-26 build #1, which failed at the trusted registration assertion for `SCMSource.getCredentialsId()`. Read-only follow-up confirmed source ID and project ID match the pinned candidate, but the configured discovery credential ID does not; the expected ID is available in the source scope, while the configured ID is not. Build cause is `BranchIndexingCause`; no `SCMRevisionAction`, GitLab status, auto-merge, or dispatch was observed. Do not retry until the credential reference is reconciled and read back.
- L13 — Read-only diagnostics established the source's `credentialsId` was empty while the already-existing pinned discovery credential is available in the Multibranch scope. An initial transform precondition failed and `update-job` rejected the resulting empty XML; readback confirmed no change.
- L14 — A corrected XML transform changed only the empty `credentialsId` to the already-existing `inkscroller-d4e-discovery` reference and disabled the folder before retry. Readback confirmed expected source/project/credential identity, filter `^MR-26$`, `prune=false`/`abort=false`, and MR-23/MR-24 job history intact. No token was read, rotated, or printed.
- L15 — A later redundant transform correctly failed its guard because the credential reference was already repaired; its empty XML payload was rejected. Final readback confirms the expected reference remains in place, the folder is disabled, and MR-26 build #1 remains the only failed build with no revision action. No further scan has started.
- L16 — Re-enabled the narrowly filtered folder after reading back the corrected source credential. Live status confirms filter `^MR-26$`, the same no-prune/no-abort retention, old MR-23/MR-24 jobs and build counts intact, and no indexing running or queued. No new build has started; one explicit canary scan is ready.
- L17 — Scheduled exactly one Multibranch index using the verified single-MR filter and retention protection. The scan completed `SUCCESS` with no error but reported no MR head changes; MR-26 build #1 stayed failed and no MR pipeline/status was created. To exercise the corrected source credential, the canary needs one new docs-only source commit so the existing non-draft MR gets a new head revision.
