# Android architecture proposal

Accepted owner choices for the proposed WU1 foundation are one app module, feature-first package boundaries/Clean Architecture, Kotlin/Compose, Material 3 adapted to InkScroller tokens and Cinematic Canvas, Gradle Kotlin DSL + Version Catalog, Koin, Coroutines/Flow/StateFlow/ViewModel, Retrofit + OkHttp, Kotlin Serialization, and Navigation Compose. This document records accepted architecture and planned boundaries. Room, DataStore, Paging 3, Coil, and WorkManager are scope-gated. Preserve API v1.0.1 compatibility. See [design inventory](../migration/design-system-inventory.md) and [API inventory](../migration/api-contract-inventory.md).

## Accepted choices and implementation boundaries

| Area | Owner decision / boundary | Tradeoff and alternative / when not to use |
|---|---|---|
| Architecture | One app module; feature-first package boundaries with Clean Architecture separation. | Feature ownership with presentation/domain/data boundaries; no Gradle modules without proven independent build/reuse need. |
| Language and UI | Kotlin + Jetpack Compose; single-activity shell. | Native direction accepted; XML only if a concrete integration constraint requires it. |
| Design system | Material 3 adapted to InkScroller tokens and Cinematic Canvas. | Components are primitives, not product styling; preserve identity. |
| Build | Gradle Kotlin DSL + Version Catalog. | Centralized declarations; versions must satisfy the WU1 compatibility matrix. |
| Dependency injection | Koin with constructor injection and Kotlin DSL. | See ADR-001; verify dependency graphs and scope behavior as modules are introduced. |
| Async and state | Coroutines, Flow, StateFlow, and ViewModel. | Structured concurrency and lifecycle-aware state; INK-272 remains a client resilience constraint, not control of backend Jikan latency. |
| HTTP | Retrofit + OkHttp behind repository/data-source boundaries. | One stack with bounded timeouts, cancellation, auth and testability; Retrofit/OkHttp 5 interoperability remains to be confirmed through dependency resolution and contract tests. |
| Serialization | Kotlin Serialization DTOs. | Compiler plugin follows selected Kotlin Gradle plugin; runtime is versioned independently. |
| Persistence | DataStore for simple preferences only when required; Room deferred until durable relational/offline query requirements justify it. | Do not mirror Flutter infrastructure without requirements; define cache/offline behavior first. |
| Pagination | Paging 3 only when WU2 demonstrates incremental large-list needs. | Simpler loading for bounded lists. |
| Images | Coil deferred to reader feature scope. | Validate formats, cache and lifecycle when reader work is authorized. |
| Background work | WorkManager only if authorized work requires durable deferrable retries. | Visible-session work remains coroutine-scoped. |
| Navigation | Navigation Compose. | Supports route/back-stack/deep-link needs without parallel custom infrastructure. |
| Tests | Unit tests for mapping/domain rules; integration/contract tests for repository and HTTP behavior; instrumentation tests for critical Android/Compose flows and platform integration. | Unit tests are fast and deterministic; integration and instrumentation tests give broader boundary/device confidence but cost more to maintain and run. Use the narrowest level that proves each behavior; do not imply tests or runtime behavior already exist. |

## Application identity and environments

Flutter Android build source verifies namespace/base ID `dev.devdigi.inkscroller`; `dev` suffix `.dev`, `staging` suffix `.stg`, and `pro` base ID without suffix (`android/app/build.gradle.kts:52-77,98-120`). Preserve these source-verified identities/flavors where supported by owner policy. App names and Firebase setup must be validated without copying credential/config content. No key properties, keystore, or signing materials were inspected. The native foundation now contains build and application files. The DEV flavor has passed build and device smoke validation.

## WU1 boundary and validation warning

WU1 may build only the native project foundation, build/dependency configuration, IDs/flavors, minimal architecture/DI foundation, Compose shell, environment configuration, networking foundation, DEV connectivity smoke, initial automated tests, and local quality gates. Begin with one Android app module and feature/package boundaries; do not create modules or adopt optional infrastructure until requirements justify them. Full browse/search/detail remains WU2. Do not start WU1 before explicit owner acceptance of WU0.

Current official-document snapshot and compatibility analysis are in the [WU1 implementation plan](../migration/wu1-implementation-plan.md). The choices above reflect owner direction; version evidence is date-bounded and does not prove the target has synced or built.

## Risks to resolve before implementation

1. Confirm API v1.0.1 route/DTO compatibility and clarify `/chapters/manga/{id}/languages` response variants from local backend source; deployed behavior is unknown.
2. Resolve owner acceptance and handling expectations for INK-271 and INK-272; issue root causes and statuses are not established by inspected source.
3. Validate Firebase/environment provisioning and app-ID registration without exposing or copying secrets.
4. Define cache freshness/offline behavior, account/library sync, and reader progress semantics before choosing persistence or pagination.
5. Test design adaptation on Android form factors, system insets, font scale, accessibility, and performance while preserving the existing Cinematic Canvas identity.

## WU1.4I — Dependency injection decision

The owner selected Koin instead of Hilt on 2026-12-16.

See [ADR-001](../decisions/adr-001-dependency-injection.md).
Earlier Hilt implementation and validation records remain
historical evidence.

One app module, feature-first Clean Architecture and the
existing networking stack remain unchanged.
