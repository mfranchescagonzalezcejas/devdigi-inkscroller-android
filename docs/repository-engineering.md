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
| Escalation | Support and security escalation path | `<UNRESOLVED_ESCALATION_DECISION>` | `<UNRESOLVED_OWNER>` | `<UNRESOLVED_RATIONALE>` | `<UNRESOLVED_EVIDENCE>` | `<UNRESOLVED_STATUS>` |
| Change governance | Branch, merge, commit, review, and traceability approach | Jira planning and ODD task records; remote branch policy deferred to WU4 | Project owner | Traceable and incremental development | INK-273 and WU1 task record | Partially accepted |
| Dependencies | Update ownership, review cadence, security response, and compatibility evidence | Version Catalog; retain validated template tuple | Project owner | Avoid unnecessary dependency upgrades | Neutral template and DEV debug build passed | Accepted baseline |
| Hooks | Choose, decline, or defer a local change-check mechanism | Deferred | Project owner | No hook policy selected yet | Template does not install hooks | Deferred |
| Testing | Choose, decline, or defer testing expectations and evidence | Gradle lint, JVM, build and instrumentation gates | Project owner | Deterministic local verification | DEV build and lint passed; JVM NO-SOURCE | In progress |
| CI | Choose, decline, or defer automated validation and exception handling | Deferred; Jenkins is a candidate | Project owner | Repository governance must be reconciled first | INK-278 | Deferred |
| Dependency automation | Choose, decline, or defer dependency-update automation | Deferred | Project owner | Version Catalog remains authoritative | Template baseline | Deferred |
| Releases | Choose, decline, or defer versioning, approval, notes, rollback, and publication decisions | Preserve published app identity; release policy deferred | Project owner | Future Flutter-to-Kotlin update compatibility | INK-277 and validated Flutter baseline | Deferred |
| AI review | Choose, decline, or defer optional AI-assisted review | Gentle AI integration planned; RDD/GGA policy pending | Project owner | Preserve deterministic tests and manual review fallback | Existing ODD workflow | Pending verification |
| Public readiness | Publication readiness, residual-risk acknowledgement, and private-channel readiness | Not authorized for publication | Project owner | Native implementation and privacy review incomplete | WU1 authorization boundaries | Deferred |

## Quality evidence

Add one row for every quality category the adopter declares applicable. Each row must contain exactly one canonical command, one documented procedure, or `N/A`; do not record more than one method in the same row. If `N/A` is selected, state why the category is inapplicable and retain the owner, rationale, evidence, and status.

| Area | Decision | Choice | Owner | Rationale | Evidence | Status |
|---|---|---|---|---|---|---|
| Quality evidence | `<QUALITY_CATEGORY>` | `<ONE_COMMAND_OR_ONE_DOCUMENTED_PROCEDURE_OR_N_A>` | `<UNRESOLVED_OWNER>` | `<UNRESOLVED_RATIONALE_OR_N_A_REASON>` | `<UNRESOLVED_EVIDENCE>` | `<UNRESOLVED_STATUS>` |

## ODD lifecycle

| Area | Decision | Choice | Owner | Rationale | Evidence | Status |
|---|---|---|---|---|---|---|
| ODD | Development workflow | ODD task records in `odd/tasks/` | Project owner | Preserve the existing development workflow | WU0 task record | Accepted |
| ODD | Active work | One scoped task record per work unit | Project owner | Traceable scope, authorization and acceptance criteria | Task plan and progress evidence | Accepted |
| ODD | Completed work | Preserve completed task records and validation evidence | Project owner | Maintain auditable development history | Closeout records | Accepted |
| ODD | Tool integration | Optional Gentle AI integration | Project owner | Documentation and quality gates must remain usable independently | Local integration verification pending | Pending verification |

## Stack-template extension

Stack templates inherit this contract. Resolve inherited decision values and append only stack-specific decision rows when needed; do not copy baseline policy sections or matrix rows.

## Android template evidence

These rows extend the universal contract; they do not select an adopter's product, provider, account, or release policy.

| Area | Decision | Choice | Owner | Rationale | Evidence | Status |
|---|---|---|---|---|---|---|
| Android tooling | Current product tuple (template values retained in WU1 history) | AGP 9.1.1; Gradle Wrapper 9.9.4; Java 25 launcher/daemon/Kotlin toolchain; Java source/target 17; Kotlin/Compose compiler 2.4.10; Compose BOM 2026.06.00; compileSdk/targetSdk 37; minSdk 24 | Project owner | Preserve the owner-validated build tuple; keep compile compatibility separate from bytecode/source target. | WU1.4E owner-reported: 89/89 tasks passed; wrapper distribution checksum `b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b`; inspected wrapper JAR SHA-256 `621008afc4f5d59357fcf06ffa644dd5aade5e091bdc363742710445f73cdaf8`. Active values are also recorded in Version Catalog, `app/build.gradle.kts`, daemon JVM criteria and wrapper properties. | Current tuple owner-validated (reported) |
| Android environment | Compatible IDE reference | Quail 2 | `<UNRESOLVED_OWNER>` | Verified compatibility reference only; it is not a dependency or project pin. | https://developer.android.com/studio/releases#quail-2-0 | Accepted template baseline |
| Android build | Debug build | `./gradlew :app:assembleDevDebug` | `<UNRESOLVED_OWNER>` | Confirms the neutral debug application compiles with the approved toolchain. | Run the command and record the result. | Accepted template baseline |
| Android lint | Android Lint | `./gradlew :app:lintDevDebug` | `<UNRESOLVED_OWNER>` | Android Lint is the built-in v1 static-analysis gate; no additional static-analysis tool is required. | Run the command and record the result. | Accepted template baseline |
| Android JVM tests | JVM test task | `./gradlew :app:testDevDebugUnitTest` | `<UNRESOLVED_OWNER>` | Retains a canonical JVM quality command without inventing a tautological starter test when no meaningful pure-JVM behavior exists. | Run the command and record the result. | Accepted template baseline |
| Android instrumentation | Connected smoke test | `./gradlew :app:connectedDevDebugAndroidTest` | `<UNRESOLVED_OWNER>` | Instrumented validation remains a separate gate because it requires a configured device or emulator. | Run when a device/emulator is available; record an unavailable prerequisite separately. | Accepted template baseline |
| Android static tooling | Formatter/static-analysis policy | No ktlint, Spotless, Detekt, or Kover in v1 | `<UNRESOLVED_OWNER>` | Avoid overlapping maintenance until product logic demonstrates a need. | Android build, lint, and JVM test rows. | Deferred by design |
| Android dependencies | Review policy | Version catalog is authoritative; no Dependabot/Renovate in v1 | `<UNRESOLVED_OWNER>` | Review catalog and wrapper monthly and immediately after an advisory; preserve the compatible tuple. | Recorded review cadence. | Adopter executes |
| Android hooks and CI | Local and automated validation | No hook files; provider-neutral commands only | `<UNRESOLVED_OWNER>` | Lefthook is cross-platform and Node-free, but clone-local installation adds friction; Husky requires Node/npm; native hooks are unmanaged. Future projects may choose hooks. GGA is optional only if project-local, unavailable-safe, credential-free, and never baseline-required. CI provider and device capability remain adopter choices. | No hook, CI, formatter, or provider configuration exists. | Deferred by design |
| Android releases | Adoption-owned release controls | Replace app ID/namespace, display name, minSdk if needed, signing, distribution, CI, release/versioning, dependency updates, and hook policy | `<UNRESOLVED_OWNER>` | Keep template identities and release controls neutral/public-safe. | `BOOTSTRAP.md` adoption checklist. | Unresolved adoption work |
