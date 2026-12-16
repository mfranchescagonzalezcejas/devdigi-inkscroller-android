# Test and quality-gate parity

The Flutter repository contains focused automated tests and CI configuration, but this audit ran neither Flutter tests nor CI. Presence is not pass evidence. Android has no test/build project yet and remains **NOT STARTED**. See [feature parity](feature-parity-matrix.md), [baseline](flutter-baseline.md), and [roadmap](implementation-roadmap.md).

## Reference coverage inventory

| Area | Source test evidence | Android acceptance proposal |
|---|---|---|
| Router / shell | `test/core/router/app_routes_test.dart`, `app_router_test.dart` | Test route mapping, auth redirect state matrix, route extras/deep links, invalid IDs and tab state preservation. |
| Theme / design | `test/core/design/design_tokens_regression_test.dart`, `typography_layout_test.dart`; `test/core/theme/app_theme_test.dart`; `test/core/widgets/theme_aware_widgets_test.dart` | Token-role regression checks, both themes, text scaling, touch targets, adaptive layout, semantic contrast and component screenshots where deterministic. |
| Network / API | `test/core/network/dio_client_test.dart`; library datasource/model tests and backend route/schema tests in local source | Test request method/path/query/body, DTO decoding, auth header boundary, timeout/network/HTTP errors, retry constraints, pagination and external chapter handling. Do not treat source test existence as backend runtime validation. |
| Manga / catalogue | `test/features/library/domain/usecases/{get_manga_list,search_manga,get_manga_languages,get_manga_chapters}_test.dart`; `test/features/library/data/{datasources,models,mappers,repositories}` | Cache hit/miss, initial loading/error/empty, filtering, pagination, language selection, source confidence, dedupe and retry. Explicitly protect INK-271 behavior without claiming issue cause. |
| Detail / reader / progress | `test/features/library/presentation/pages/{manga_detail_page,reader_page}_test.dart`; provider/notifier/model and `chapter_progress_utils_test.dart` | Detail/chapter request independence from Jikan, external-only route behavior, vertical/paged mode, progress restore and persistence failures. INK-272 remains owner-provided; no runtime test run. |
| Auth / profile | `test/features/auth/**`, `test/features/profile/**` | Input validation, Firebase state transitions, verified/unverified/guest redirects, token handling, profile guest/auth states and error recovery. |
| Home / preferences / settings | `test/features/home/**`, `test/features/preferences/**`, `test/features/settings/**` | Home loading/recommendation classification, preference resolution/local persistence, destructive action confirmation, cleanup/cache operations. |
| Localization / safety | `test/core/compliance/p0_f4_content_rating_audit_test.dart`, `p0_f5_secrets_audit_test.dart`; language ARBs | Content-rating policy, no secrets in source/logs, English/Spanish string coverage, accessibility and request-safe diagnostics. Never inspect key material to perform this audit. |

## CI evidence and limits

Flutter CI/release workflows exist under `.github/workflows/{ci,prepare-release,release}.yml`; this establishes configuration presence only. No workflow was run. Backend tests were not run and backend service was not started. No Android tests, build, emulator/device smoke test, or lint ran because the target has no app/build foundation. WU1 should establish deterministic unit/UI tests and local quality gates; WU2 adds feature acceptance coverage. DEV API connectivity smoke is expressly part of WU1 but is not evidence of staging/production runtime correctness.

## WU0 validation result

Passive documentation has no meaningful RED/GREEN code test. Structural readback, exact-path scope check, status check, and key-claim search are the proportionate verification. No test pass is claimed; runtime behavior remains **NOT VERIFIED**. See [roadmap](implementation-roadmap.md) for gates.
