# WU0 — Android migration audit closeout

## Objective

Close the accepted WU0 review with only the requested bounded documentation corrections and prepare an owner-reviewable WU1 plan. Do not repeat the accepted inventory audit, create Android build/app sources, or start WU1 implementation.

## Problem and rationale

The target repository is an unborn Android `main` branch without app source or build configuration. The Flutter reference and backend are local, separate repositories. Their evidence must be recorded with source/runtime confidence distinguished, without changing either reference repository.

## Scope and constraints

- Authorized outputs: bounded updates to accepted migration/architecture docs, the WU1 plan, and this WU0 task record.
- All changes stay inside this repository.
- Flutter and backend repositories remain read-only. Public official documentation retrieval is authorized for the WU1 plan; no remote code/service operation, credential inspection/copy, signing changes, backend changes, Jira changes, commit, push, or deployment.
- Android implementation status is `NOT STARTED`, never `FAILED`.
- WU1 waits for explicit owner acceptance of WU0.
- The canonical Jira sequence is INK-274/WU0 through INK-281/WU7; Android functional slices under WU2 use WU2.x labels only.
- Existing Flutter design identity, API v1.0.1 compatibility, INK-271/INK-272 non-reproduction, app IDs/flavors, and `.atl/` governance must be documented carefully.

## Planned work and route

| ID | Task | Route and trigger | Acceptance |
|---|---|---|---|
| WU0.1 | Inspect repo governance and map reference source evidence | Delegated read-only explorer; evidence exceeded inline batch and writing preparation spans multiple repos | Evidence includes `.atl/`, OpenSpec status, Flutter routes/features/design/API/tests, backend schemas/handlers/tests, and verified identity/flavors; unknowns are explicit |
| WU0.2 | Create baseline, feature, API, design, test, architecture, and roadmap docs | One delegated writer; seven non-trivial documentation files and research required | All requested paths exist, cite evidence, record uncertainties, remain within scope, and do not implement Android code |
| WU0.3 | Read back and validate all WU0 outputs | Parent structural readback and bounded checks; passive documentation | ✅ Completed after correcting exact API and screen-route omissions; all seven outputs and architecture coverage read back; owner review remains the acceptance gate |
| WU0.4 | Correct bounded API contract and route/screen evidence | Documentation-only correction after parent review; source repos read-only; no WU1 | Verify cited Flutter client and backend source/schema separately; document runtime as **NOT VERIFIED**; preserve API v1.0.1 and owner constraints INK-271/INK-272; make no implementation change |
| WU0.5 | Complete Android architecture technology coverage | Bounded documentation-only correction to the architecture proposal and this task record | Evaluate each requested architectural/library/test item as a proposal/candidate or justified deferral; state tradeoffs and alternatives; preserve source-verified identity/flavors, Cinematic Canvas, and the WU1 boundary; leave version/toolchain/API validation outstanding |
| WU0.6 | Apply INK-274 bounded corrections | Delegated writer; only user-identified WU corrections, no repeat baseline audit | Canonical WU map, pages/health API contracts, backend pin/divergence, and accurate INK-272 responsibility are documented; INK-271/272 remain open |
| WU0.7 | Prepare WU1 implementation plan | One delegated writer; multi-file documentation plus official version evidence and local toolchain facts | Plan defines compatibility matrix, package structure, IDs/flavors, Firebase/env strategy, shell/networking, test plan, DEV health checks, quality gates, safe first-commit contents and explicit remote-operation gate; no Android source/build created |
| WU0.9 | Resolve final plan consistency findings | Bounded documentation correction from parent readback; no new audit | Every user-visible feature has a WU2.x mapping; roadmap enumerates WU2.x slices; official Kotlin 2.5.0 release is distinguished from the latest Android-compatible KGP evidence; compatibility claim and context note are accurate |
| WU0.8 | Verify bounded corrections and stop for approval | Parent readback and status check; passive documentation | ✅ Completed: only approved docs/task record changed; backend/Flutter clean and unchanged; final target Git status recorded; WU1 remains unstarted |

## Feature document paths

- `docs/migration/flutter-baseline.md`
- `docs/migration/feature-parity-matrix.md`
- `docs/migration/api-contract-inventory.md`
- `docs/migration/design-system-inventory.md`
- `docs/migration/test-parity-matrix.md`
- `docs/architecture/android-architecture-proposal.md`
- `docs/migration/implementation-roadmap.md`
- `docs/migration/wu1-implementation-plan.md`

## Verification

- No meaningful deterministic RED/GREEN code test applies to passive audit documentation; use structural readback and repository-scope/status checks.
- Verify exact Flutter HEAD, version, describe, clean state, worktree count, and remote with local Git metadata only.
- Confirm API/source/runtime confidence distinctions, API `1.0.1`, INK-271/INK-272 treatment, Android `NOT STARTED`, and WU1 deferral.
- Report checks not run; do not imply configured Flutter/backend tests passed.
- For WU1 planning, cite current official Android/Kotlin/library documentation and distinguish a planning matrix from a build-tested matrix.

## Progress and evidence

- ✅ WU0.1: Flutter baseline identity verified locally; target found as unborn `main` with `.atl/` only; no target app/build/test/doc source or remote. Flutter/backend mapping inspected read-only. API v1.0.1 is the required compatibility target. Android IDs/flavors are source-verified in Flutter Gradle. `.atl/skill-registry.md` describes an autogenerated delegator index; target had no OpenSpec tree/root `AGENTS.md`. Backend has separate `AGENTS.md` and `openspec/config.yaml`, not target policy.
- ✅ WU0.2: Created seven linked documentation closeout files. Source citations distinguish Flutter-client/backend-source evidence from runtime (not verified); recorded API gaps/omitted routes, ID/flavor/design identity, owner-provided INK-271/272 constraints and proposed staged work. No implementation or backend changes.
- ✅ WU0.3: Parent read back all seven deliverables and the task record after the API/route and architecture corrections; structural claims and WU1 acceptance gate checked. Final `git status --short --untracked-files=all` lists only the pre-existing `.atl/` registry/cache, `.idea/` files, plus the seven requested docs and this task record. `git diff --stat` and `git diff --check` have no tracked-file output because target files are untracked. No app/runtime/tests/build/CI executed. Android remains **NOT STARTED**.
- ✅ WU0.4: Bounded correction is limited to `docs/migration/api-contract-inventory.md`, `docs/migration/feature-parity-matrix.md`, and this task record. Verified source distinctions include Manga/Chapter model asymmetry, the dual chapter-language parsers, library request/response mismatches, preferences null-vs-omitted behavior, differing auth/error policies, and backend timeout middleware vs client timeout. The chapter-list `lang` concern was checked: it is not a direct handler parameter, but the injected backend dependency does accept it as a query parameter (`app/core/dependencies.py:178-194`). Route strings/screens are mapped from `app_routes.dart:2-19` and `app_router.dart:110-230`; search/preferences have no standalone routes. Runtime remains **NOT VERIFIED**.
- ✅ WU0.5: Expanded `docs/architecture/android-architecture-proposal.md` to explicitly evaluate feature-first architecture; Kotlin/Compose; Material 3 with InkScroller tokens and Cinematic Canvas preservation; Gradle Kotlin DSL/version catalogs; Hilt; Coroutines/Flow/StateFlow/ViewModel; Retrofit/OkHttp; Kotlin Serialization; Room/DataStore; conditional Paging 3, Coil, and WorkManager; Navigation Compose; and unit/integration/instrumentation tests. Owner-accepted core choices are distinguished from optional scope-gated libraries. No app implementation, build, code test, or remote/context research was performed.
- ✅ WU0.6: Corrected the canonical INK-274—INK-281 roadmap and WU2.x ordering; added exact `/chapters/{chapter_id}/pages`, `/ping`, and `/ready` source contracts; recorded local backend pin/ancestor comparison; and clarified client-only INK-272 resilience. INK-271/272 remain OPEN (owner-directed; no Jira lookup). No Jira query, backend change, or repeat audit.
- ✅ WU0.7: Created owner-reviewable [WU1 implementation plan](../../docs/migration/wu1-implementation-plan.md) with date-bounded official compatibility matrix, architecture/IDs/config boundaries, sequenced implementation and test gates, DEV authorization gate, acceptance checklist, safe first-commit boundary, governance status, and SDK CLI incident. Local toolchain observations include JDK 17.0.20.1; Gradle 9.7.1 with embedded Kotlin 2.4.0; no standalone `kotlinc`; SDK platforms 33, 34, 35, 36, 36.1; build-tools 30.0.3/35.0.0/36.0.0/36.1.0/37.0.0; emulator and API 37 image. `JAVA_HOME`, `ANDROID_HOME`, and `ANDROID_SDK_ROOT` unset; no target wrapper. Proposed wrapper 9.9.4 because local Gradle 9.7.1 is below KGP 2.4.21's Gradle 9.9.0 minimum. Official references are snapshot dated 2026-12-13; no dependency resolution/build performed. Legacy SDK Manager `--list_installed` unexpectedly downloaded/unpacked Android CLI replacement; no rollback attempted. `.atl/` and `.idea/` left untouched.
- ✅ WU0.9: Mapped all feature rows to named WU2.x slices and separated the WU1 shell/networking foundation from WU2.7 parity integration; enumerated WU2.1–WU2.7 as subdivisions of INK-276/WU2, with auth/access dependencies before catalogue. Corrected Kotlin wording: 2.5.0 is the latest stable Kotlin release, while KGP 2.4.21 is selected as the latest stable version explicitly supported by the checked Android compatibility table; platform/minSdk/targetSdk install and approval boundaries are documented. Clarified official docs were fetched despite the Context7 quota block, and compatibility evidence is dated and unbuilt. No app/build/backend source changes.
- ✅ WU0.8: Parent read back the bounded corrections and WU1 plan; structural check confirmed all 11 feature rows with WU references use named slices or bounded dependencies. `git diff --check` reported no tracked whitespace errors; target has no tracked changes and reports `.atl/`, `.idea/`, `docs/`, and `odd/` as untracked. Flutter and backend final `git status --short --branch` checks are clean. No app/build files, tests, builds, Jira lookups, backend/DEV calls, commits or remote operations were made. Android remains **NOT STARTED**.

## Next step

Owner reviews the corrected canonical roadmap, WU1 plan, backend identity comparison, toolchain matrix, and SDK CLI side effect. Stop before creating Android build/application source. WU1 implementation remains gated on explicit owner approval; no commit or remote health request is authorized in this task.


## WU0.10 — Supplemental release evidence

- Record the validated Flutter 1.1.2 (38) candidate,
  CI run, artifact integrity and signing evidence.
- Record owner-reported production functional tests
  and external mobile connectivity.
- Preserve the original source inventory and its
  historical verification limits.
- See [supplemental baseline evidence](../../docs/migration/flutter-baseline.md).
- Android implementation remains NOT STARTED.
- WU0 owner acceptance and WU1 authorization remain
  separate gates.
