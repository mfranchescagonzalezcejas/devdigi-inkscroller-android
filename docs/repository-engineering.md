# Repository Engineering Contract

This is the durable, canonical record of repository-operating decisions and their evidence. It records decisions; it does not configure or implement them. Complete it during adoption and update it when an accepted decision changes.

## How to use this contract

1. Replace each unresolved placeholder with a decision, an explicit decline or deferral, or `N/A` where the decision is inapplicable.
2. Assign an owner, explain the rationale, and link or describe the evidence for every applicable row.
3. Keep the status current. `N/A` is a completed applicability decision, not unresolved work.

| Area | Decision | Choice | Owner | Rationale | Evidence | Status |
|---|---|---|---|---|---|---|
| Repository identity | Repository name and purpose | devdigi-inkscroller-android: native Android client | Project owner | Preserve InkScroller product identity | INK-273 and INK-275 | Accepted |
| Ownership | Maintainers and decision authority | Project owner controls scope and acceptance | Project owner | Explicit authorization and review boundaries | WU0 acceptance and WU1 authorization | Accepted |
| Escalation | Support and security escalation path | Jira for planning; GitLab for code collaboration; GitHub private vulnerability reporting configured | Project owner | Separate public work from sensitive reports | PUB1 security review; API configuration verified; delivery test pending | Pending validation |
| Change governance | Branch, merge, commit, review, and traceability approach | GitLab canonical repository; GitHub push mirror; Jira INK; ODD; Conventional Commits; main and develop with focused merge requests | Project owner | Preserve traceability and repository authority | PUB1.6C/D: SSH mirror and branch rules verified | Verified; protected MR workflow and mirror accepted |
| Dependencies | Update ownership, review cadence, security response, and compatibility evidence | Version Catalog; retain the validated product tuple; monthly and advisory-driven review | Project owner | Preserve compatibility without unnecessary upgrades | WU1 toolchain evidence | Accepted baseline |
| Hooks | Local change checks | Lefthook: staged hygiene/secrets, Conventional Commits, pre-push ordinary gate | Project owner | Fast feedback without duplicate Gradle execution or AI | WU1.7B.2/B.3; MR !8 integrated | Accepted; hooks and evidence reuse verified |
| Testing | Testing expectations and evidence | Gradle lint, JVM, build and instrumentation gates | Project owner | Deterministic local verification | WU1.4K owner acceptance: 18 JVM tests, 6 instrumented tests, 7/7 manual checks and 8/8 individual previews; MRs !4–!6 integrated | WU1.4–WU1.6 accepted; advanced accessibility and WU1.5 tablet/focus/recreation checks transferred to WU3 / INK-277 |
| CI | Automated validation and exception handling | Trusted Jenkins v2 ordinary CI with explicit retry authorization; green pipelines required; human review is manual; no automatic merges | Project owner | Keep validation deterministic and separate from repository publication | WU1.8 closeout: MR !30 integrated at `dabefab2029c86a1d8398347b2f4d0002368072e`, pipeline #3223422273 SUCCESS, retained dispatcher/enrollment evidence | Historical operational acceptance retained; MR !32 integrated; MR !31 final gate pending; Spotless/ktlint, native GitLab approvals, and pruning improvements deferred to INK-276 |
| Dependency automation | Choose, decline, or defer dependency-update automation | Deferred | Project owner | Version Catalog remains authoritative | Template baseline | Deferred |
| Releases | Choose, decline, or defer versioning, approval, notes, rollback, and publication decisions | Preserve published app identity; release policy deferred | Project owner | Future Flutter-to-Kotlin update compatibility | INK-277 and validated Flutter baseline | Deferred |
| AI review | AI-assisted review policy | No GGA or CodeRabbit integration required or installed by this project | Project owner | Deterministic validation and no AI subscription consumption | WU1.7B.2/B.3 decision | Accepted direction |
| Public readiness | Publication readiness, residual-risk acknowledgement, and private-channel readiness | Public GitLab repository and downstream GitHub mirror; initial publication authorized and completed | Project owner | Preserve privacy and publication control | PUB1 staged audit and Gitleaks passed; initial local commit created | License accepted; initial publication authorized; report delivery test pending |
| Licensing | Project and third-party licenses | Proprietary license matching the original Flutter client; preserve third-party licenses | Project owner | Do not grant distribution rights without approval | Original font OFL checksum verified; Flutter LICENSE verified against main and develop | Accepted |
| Documentation | Technical work-unit closeout | Keep repository technical contracts, ODD and Notion operational guides synchronized; distinguish native Android from Flutter | Project owner | Traceable and reusable procedures without duplicate product projects | WU1.7 documentation policy | Accepted |

## Quality evidence

Add one row for every quality category the adopter declares applicable. Each row must contain exactly one canonical command, one documented procedure, or `N/A`; do not record more than one method in the same row. If `N/A` is selected, state why the category is inapplicable and retain the owner, rationale, evidence, and status.

| Area | Decision | Choice | Owner | Rationale | Evidence | Status |
|---|---|---|---|---|---|---|

## ODD lifecycle

| Area | Decision | Choice | Owner | Rationale | Evidence | Status |
|---|---|---|---|---|---|---|
| ODD | Development workflow | ODD task records in `odd/tasks/` | Project owner | Preserve the existing development workflow | WU0 task record | Accepted |
| ODD | Active work | One scoped task record per work unit | Project owner | Traceable scope, authorization and acceptance criteria | Task plan and progress evidence | Accepted |
| ODD | Completed work | Preserve completed task records and validation evidence | Project owner | Maintain auditable development history | Closeout records | Accepted |
| ODD | Tool integration | No required AI reviewer or Gentle integration | Project owner | ODD documentation and deterministic checks work independently | WU1.7B.2/B.3 decision | Accepted direction |

## Stack-template extension

Stack templates inherit this contract. Resolve inherited decision values and append only stack-specific decision rows when needed; do not copy baseline policy sections or matrix rows.

## Android template evidence

These rows extend the universal contract; they do not select an adopter's product, provider, account, or release policy.

| Area | Decision | Choice | Owner | Rationale | Evidence | Status |
|---|---|---|---|---|---|---|
| Android tooling | Current product tuple (template values retained in WU1 history) | AGP 9.1.1; Gradle Wrapper 9.9.4; Java 25 launcher/daemon/Kotlin toolchain; Java source/target 17; Kotlin/Compose compiler 2.4.10; Compose BOM 2026.06.00; compileSdk/targetSdk 37; minSdk 24 | Project owner | Preserve the owner-validated build tuple; keep compile compatibility separate from bytecode/source target. | WU1.4E owner-reported: 89/89 tasks passed; wrapper distribution checksum `b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b`; inspected wrapper JAR SHA-256 `621008afc4f5d59357fcf06ffa644dd5aade5e091bdc363742710445f73cdaf8`. Active values are also recorded in Version Catalog, `app/build.gradle.kts`, daemon JVM criteria and wrapper properties. | Current tuple owner-validated (reported) |
| Android environment | Compatible IDE reference | Quail 2 | Project owner | Verified compatibility reference only; it is not a dependency or project pin. | https://developer.android.com/studio/releases#quail-2-0 | Accepted template baseline |
| Android build | Debug build | `./gradlew :app:assembleDevDebug` | Project owner | Confirms the InkScroller DEV application compiles with the approved toolchain. | Run the command and record the result. | Accepted template baseline |
| Android lint | Android Lint | `./gradlew :app:lintDevDebug` | Project owner | Android Lint is the built-in v1 static-analysis gate; no additional static-analysis tool is required. | Run the command and record the result. | Accepted template baseline |
| Android JVM tests | JVM test task | `./gradlew :app:testDevDebugUnitTest` | Project owner | Validates implemented JVM behavior with deterministic tests. | Run the command and record the result. | Accepted template baseline |
| Android instrumentation | Connected smoke test | `./gradlew :app:connectedDevDebugAndroidTest` | Project owner | Instrumented validation remains a separate gate because it requires a configured device or emulator. | Run when a device/emulator is available; record an unavailable prerequisite separately. | Accepted template baseline |
| Android static tooling | Formatter/static-analysis policy | No ktlint, Spotless, Detekt, or Kover in v1 | Project owner | Avoid overlapping maintenance until product logic demonstrates a need. | Android build, lint, and JVM test rows. | Deferred by design |
| Android dependencies | Review policy | Version catalog is authoritative; no Dependabot/Renovate in v1 | Project owner | Review catalog and wrapper monthly and immediately after an advisory; preserve the compatible tuple. | Recorded review cadence. | Adopter executes |
| Android hooks and CI | Local and automated validation | Optional clone-local Lefthook installation; tools/validate; trusted Jenkins v2 ordinary CI | Project owner | Keep local hooks distinct from Jenkins authority | MR !30 integration and WU1.8 operational evidence; no RDD requirement | Historical acceptance retained; current MR !31 ordinary CI and manual review remain required |
| Android releases | Adoption-owned release controls | Product identity and dev/staging/pro flavors established; release signing, versioning and distribution deferred | Project owner | Preserve compatibility with the published Flutter app | Android build configuration and WU1 evidence | Identity accepted; release work pending |

## Publication checkpoint

PUB1 preserves the accepted WU0 inventory and current WU1 work
without declaring WU1 complete.

The initial local commit, staged-content audit and Gitleaks
verification passed. These checks reduce disclosure risk but
do not establish the absence of every possible secret.

The repository uses a private GitLab commit email.

WU1.4I revalidated the DEV build using JDK 25.0.5.1.
Physical-device startup and Koin context instrumentation passed.
Broader accessibility and visual acceptance remain pending.

### PUB1.5 authorization

The project owner accepted initial source publication with
GitHub private vulnerability reporting enabled and its
configuration verified through the API.

End-to-end reporting remains untested and is not claimed
as completed.

GitLab is the canonical repository. GitHub is the
downstream SSH push mirror. Mirroring and branch enforcement
have been configured and verified.

### PUB1.6 repository enforcement

- Canonical GitLab project: 90401187.
- Downstream GitHub repository: 1499568427.
- SSH push mirror: 4191323.
- Repository-scoped writable deploy key: 173479368.
- Preserve divergent refs: enabled.
- Initial mirror synchronization: verified.
- GitLab main and develop: no direct push, no force push,
  merge access restricted to Maintainers.
- GitHub ruleset: 29729123, active.
- GitHub main and develop: deletion and non-fast-forward
  updates prohibited.
- GitHub Actions and GitLab CI remain disabled.
- Jenkins integration remains deferred.

GitHub fast-forward writes are not technically exclusive to
the mirror. Independent development on GitHub is prohibited
by repository policy.

MR !1 and MR !2 verified the protected-branch workflow.
Subsequent GitHub mirror synchronization passed.
PUB1 operational acceptance was recorded on 2026-12-16.
