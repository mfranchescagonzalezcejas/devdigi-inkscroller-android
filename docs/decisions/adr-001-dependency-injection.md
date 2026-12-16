# ADR-001 — Koin dependency injection

- Date: 2026-12-16.
- Decision: accepted by project owner.
- Implementation validation: DEV build and device smoke PASS.
- Related: INK-275 / WU1.4I.

## Context

The initial Android foundation used Hilt.
No product repositories or ViewModels currently depend on it.
The project owner has previous professional Koin experience.

## Decision

Use Koin Android 4.2.2 with Kotlin DSL and constructor injection.
Start Koin once from InkScrollerApplication.

Keep dependencies explicit. Do not use global service
location inside domain classes or repositories.

Introduce DI modules only when real dependencies exist.
Keep composable content and previews independent of DI.

Add graph verification and scope lifecycle tests alongside
the first real dependency modules.

## Alternatives

Hilt provides generated wiring and compile-time validation.
Koin offers Kotlin DSL and familiarity for the project owner.

No application-specific performance comparison has been run.

## Consequences

Remove Hilt and the currently unused KSP plugin.
Defer the Koin compiler plugin and Compose integration.
Reconsider KSP when persistence requirements justify it.

Preserve all other dependencies, application identity,
flavors, design system and existing networking behavior.

## References

- https://insert-koin.io/docs/support/releases/
- https://insert-koin.io/docs/setup/gradle/
- https://insert-koin.io/docs/reference/koin-android/start/

## Validation — 2026-12-16

- Koin Android 4.2.2 dependency resolution: PASS.
- Existing Android toolchain retained.
- JDK 25.0.5.1 validated.
- DEV AAR metadata, build and lint: PASS.
- JVM tests: 15 passed, zero failures or skipped tests.
- Instrumentation APK compilation: PASS.
- Physical Samsung SM-S938B, Android 17 / API 37.
- Instrumentation tests: 2 passed.
- Koin application-context resolution: PASS.
- MainActivity Compose smoke: PASS.

No application-specific performance comparison was performed.
Feature graph validation and session-scope tests remain
required when real dependency modules are introduced.
