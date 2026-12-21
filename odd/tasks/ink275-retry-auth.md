# INK-275 ordinary retry integration correction

Objective: integrate an owner-issued, trusted, single-use retry authorization without changing first-attempt behavior. Branch: `fix/275-retry-authorization`, based on accepted develop `dabefab2029c86a1d8398347b2f4d0002368072e`.
Delivery strategy: `single-pr` (one maintenance MR). Include the bounded implementation, focused integration tests, independent verification and minimal operational documentation in one work unit. Test runner: focused Python `unittest` cases from `ci/jenkins`; no historical acceptance replay and no deployment before gates.

## Specs

### S1 — Preserve ordinary first attempts and existing retry guards

> “Conservar el comportamiento de primeros intentos.”
>
> “Reutilizar Coordinator.start(b, retry=True) únicamente cuando corresponda.”

First attempts continue through `Coordinator.start(b)` unchanged. The operational path may pass `retry=True` only after a trusted permit is validated and atomically consumed. Preserve all existing journal, remote status/pipeline, controller identity, evidence, and uncertain-POST rules.

### S2 — Trusted owner authorization

> “La autoridad de retry será exclusivamente el owner mediante el plano administrativo de confianza existente”
>
> “No utilizar UserIdCause como prueba suficiente de autorización. No asumir que cualquier usuario autenticado de Jenkins es el owner. No inventar un Jenkins user ID.”
>
> “Utilizar una autorización local emitida mediante una operación administrativa explícita del owner en el host de confianza, fuera del SCM candidato y del workspace del agente.”

The permit binds project/MR, source SHA, target SHA, ref, previous terminal pipeline/job, authorized next build number, unique authorization ID, expiry, and administrative issuer identity. Candidate SCM, normal parameters, environment variables, and agent/workspace files are never authorization sources. Reuse existing private host storage and boundaries; add no service or credentials.

### S3 — Atomic one-use consumption and audit preservation

> “Implementar consumo atómico de un solo uso, protección anti-replay, validación de identidad y conservación de la autorización consumida como evidencia auditable.”
>
> “Verificar journal terminal, identidad, historial remoto, número de build superior y ausencia de intentos pendientes.”
>
> “Conservar pipelines, jobs, journals, claims, enrollments, deployments y evidencias históricas.”
>
> “No repetir POST de resultado incierto ni modificar estados terminales históricos.”

The consumed record remains durable and private. Authorization consumption cannot replace or weaken Coordinator's existing retry eligibility checks; failures before/after consumption must fail closed without a second POST or history rewrite. Preserve historical controller receipt replay by selecting suite counts only from the deployment pin bound to each enrollment; never treat old receipts as evidence for the new candidate.

### S4 — Focused public-flow integration coverage

> “Añadir tests focalizados de integración: primer intento, retry autorizado, retry no autorizado, intento pendiente, identidad incorrecta, replay, historial alterado y target obsoleto.”

Each case exercises the operational dispatch/retry boundary and asserts status POST count, journal state, enrollment/claim behavior, and whether the authorization remains available or becomes a retained consumed record.

### S5 — Scope and delivery limits

> “Trabajar en una rama de mantenimiento aislada desde develop, sin alterar el worktree de !31.”
>
> “No ejecutar el despliegue hasta verificar los gates y las identidades definitivas.”
>
> “No modificar timeouts, transporte de evidencias, credenciales, Music, PROD ni otros proyectos. No crear nuevas WU. No repetir las aceptaciones históricas.”
>
> “Detenerse únicamente ante un bloqueo real de seguridad, autoridad o integridad.”

The manual host preflight was owner-run and passed identity, pinned-deployment, private-storage, controller-spool, and candidate-sandbox checks. The dispatcher and owner share one trusted host account; the candidate authorization surface is absent from the existing dispatch schema. Preserve the documented limitation that the agent bridge is not a security boundary against a compromised agent UID. Do not deploy or alter infrastructure in this task.

## Tasks

- T1 — Implement the trusted owner permit, single-use consumption, operational retry selection, focused tests and minimal procedure. Specs: S1–S5. Route: inline. Status: complete. Work-unit commit: `5b9eb692af73cee74c49afeb96fb39bfffa962b5`. Risk: items 2, 3 and 4 (host authorization, trusted suite/evidence contract, and atomic retry/replay ordering).
- T2 — Push the maintenance branch and create/read back its GitLab MR after the local work-unit commit. Route: inline. Status: blocked pending owner-run read-only Jenkins maintenance preflight; creating the MR before proving the multibranch/agent state safe could trigger an incompatible ordinary build. GitLab owner/project/develop and local candidate identities are verified. No push, MR, deployment, merge or auto-merge occurred.

## Log

- L1 — User authorized a focused INK-275 ordinary retry integration correction on the specified accepted develop baseline. Preserve !31, use a separate maintenance worktree, reuse the existing !30 maintenance safeguards, keep all authority/publication controls, add the listed retry integration cases, and do not deploy before gates. Historical acceptance tests, timeouts, evidence transport, credentials, other projects and infrastructure are out of scope.
- L2 — Owner clarified that retry authorization is owner-only and issued by an explicit local operation in the existing trusted administrative plane; it must not rely on UserIdCause, ordinary Jenkins parameters, environment variables, SCM or agent-controlled files. The permit must bind exact candidate/attempt identity, expire, be consumed atomically once, and remain as audit evidence.
- L3 — Owner-run read-only preflight reported service identity and process stability PASS, the accepted deployment pin and manifest integrity PASS, private runtime and controller spool permissions PASS, and pinned candidate sandbox controls. Owner and dispatcher share the trusted host UID. No implementation or deployment has occurred. The existing code explicitly does not claim isolation from a compromised agent UID.
- L4 — Created isolated branch `fix/275-retry-auth` from the specified `origin/develop` baseline. The MR !31 worktree remains unchanged. No source implementation has been written.
- L5 — Test-first RED: the new first-attempt dispatch-contract test passed on the baseline. The authorized-retry integration test and new permit-store tests fail at the missing `Runtime.retry_authorizations` integration, while the baseline continues to reject retry without authority and rejects an authorization field in the controller request schema. No historical acceptance suite was run.
- L6 — The new focused tests change the deployed Python suite count. Preserve prior evidence by resolving each retained deployment's suite tuple from its SHA256SUMS-pinned `controller_authority.py` (literal AST only); keep the current deployment tuple separate and do not replay historical results as candidate evidence.
- L7 — Implemented the host-private owner permit/consume path and operational retry selection; first attempts stay on `Coordinator.start(b)`, and retry uses `Coordinator.start(b,retry=True)` only after a one-use permit is consumed. The focused local selection passed 21 `unittest` cases, including new retry/store cases and one synthetic historical suite-pin compatibility fixture. Syntax and suite-pin count checks passed; no full historical suite, Gradle/JVM, device, smoke, maintenance build, or deployment ran.
- L8 — Renamed the local maintenance branch to `INK-275-retry-authorization` to retain the repository's issue-first GitLab branch convention; the isolated worktree remains based on the same baseline.
- L9 — Created work-unit commit `5b9eb692af73cee74c49afeb96fb39bfffa962b5`. Ordinary pre-commit/commit-msg hooks passed (Gitleaks, staged whitespace, Conventional Commit). No pre-push hook, remote pipeline, host permit issuance, or deployment ran.
- L10 — Independent verifier recovery returned no candidate findings and judged S1–S5 met for local behavior. Real host permit issuance/deployment remain intentionally unverified. Its scratch directory was removed. The first verifier attempt was unverified due its own scratch-probe setup failures; it was not treated as a pass.
- L11 — Owner requested the exact DevDigi branch name `fix/275-retry-authorization`; the local branch was renamed before push. No new branch, push, MR, or Jenkins build was created.
- L12 — Owner authorized the existing GitLab `glab` session; read-only owner/project identity checks passed, remote `develop` remains at the requested baseline, and the maintenance branch is absent remotely. MR !31 remains clean and unchanged. No push was made because Jenkins maintenance preconditions are not yet proven.
