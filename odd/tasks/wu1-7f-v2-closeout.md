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

- T1 — Reconcile v2 service identity, restart, independent credential/spool read, and host retention reserve. Route: inline/manual host probes. Status: current service identity and post-restart readback pass; the first immediate UID assertion failed without recording observed IDs, so its precise cause remains unresolved.
- T2 — Create a minimal docs-only canary branch and non-draft MR targeting `develop`; run the actual v2 SCM-binding and retention acceptance. Route: inline. Status: in progress; remote branch and open MR absence verified, `develop` head confirmed.
- T3 — Assess canary result, security controls, retention, GitLab policy, and whether ordinary CI activation is justified. Route: inline. Status: pending T2.
- T4 — Reconcile WU1.8 and prepare INK-276 follow-ups; update Jira only if the issue becomes accessible and only close INK-275 if all criteria are evidenced. Route: inline. Status: pending; Jira API currently returns no visible issues for INK-275/INK-276.

## Log

- L1 — User requested continuation of WU1.7F/WU1.8 for INK-275, with accepted evidence reused, no accepted builds repeated, no credential rotation, no Music/PROD changes, no releases or automatic merges, no evidence deletion or secret disclosure, no protection weakening, and readback before retries. The local evidence location and internal host details are intentionally omitted from this repository record.
- L2 — User authorized a minimal canary branch and temporary MR solely to verify real v2 SCM binding and retention, explicitly without merge (“dale”).
- L3 — Reconciled deployed service: enabled/active, root-owned unit with expected digest; current process UID and exact command match, MainPID holds the runtime lock, and systemd InvocationID remains stable. The explicit restart returned successfully; the immediate post-restart UID assertion failed, while the subsequent independent process read showed all four UID values and proc-directory owner as 1000, exact command match, and lock held. Do not infer the original assertion's precise cause.
- L4 — After restart, the read-only runtime check passed credential metadata, empty attempt inventory, empty Jenkins controller spool, private same-filesystem archive root, and host/controller free-space reserve. Current GitLab read-only preflight passed protected-ref and merge/pipeline controls. Project approval API returned zero required approvals and no approval rules; this is not evidence of a native approval. Jira reads for INK-275 and INK-276 returned no visible issues. No live v2 canary, live stale-target test, or ordinary-CI activation has occurred.
- L5 — Next: create the authorized docs-only canary from current `develop`, verify each remote mutation by readback, and do not merge it.
- L6 — Started T2 after confirming the GitLab `develop` tip equals the accepted merge commit, the proposed canary branch is absent, and no open MR uses that source branch.
- L7 — Added a temporary docs-only canary marker and this closeout task record. `ci/jenkins/test_mr_contract.py` passed all 19 tests, including path-policy coverage; `git diff --check` passed. No accepted Android build has been repeated.
