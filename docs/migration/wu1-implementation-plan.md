# WU1 — native Android foundation (owner-review plan)

**Historical planning status: NOT STARTED (superseded by authorized WU1 implementation).**

**Current status (2026-12-16): WU1.1–WU1.3 locally implemented; WU1.4 design-system implementation is in progress with owner validation pending. WU1.4C gates are owner-reported PASS; WU1.4F adds accessibility work without running gates. Full WU1 acceptance remains pending.** Implementation starts only after the owner accepts WU0 and separately authorizes WU1. This document does not create Android build or app source. WU1 is INK-275; all functional Android work afterward stays under INK-276/WU2.x.

## Decision summary

Build one native app module under `dev.devdigi.inkscroller`, with feature-first package boundaries and Clean Architecture separation. Use Kotlin/Compose, Material 3 adapted to InkScroller tokens/Cinematic Canvas, Gradle Kotlin DSL + Version Catalog, Hilt, Coroutines/Flow/StateFlow/ViewModel, Retrofit + OkHttp, Kotlin Serialization, and Navigation Compose. Optional storage, paging, image and background libraries remain gated by actual feature requirements.

## Compatibility matrix (official-doc snapshot: 2026-12-13)

| Component | Proposed pin / rule | Local observation | Compatibility evidence and status |
|---|---|---|---|
| JDK | 17 | OpenJDK/Javac 17.0.20.1; `JAVA_HOME` unset | AGP 9.5.3 requires JDK 17; environment variable unset is not proof Java is unusable. [AGP release notes](https://developer.android.com/studio/releases/gradle-plugin) |
| Android Gradle Plugin | 9.5.3 | No target build files | Current patch snapshot; requires Gradle >=9.6.0; Build Tools 36.0.0; supports API 37. [AGP release notes](https://developer.android.com/studio/releases/gradle-plugin) |
| Gradle wrapper | 9.9.4 | System Gradle 9.7.1 | Propose 9.9.4; KGP 2.4.21 minimum is 9.9.0. Local 9.7.1 is too old for that KGP. Gradle current manual is 9.9.4 and supports AGP 9.5 alpha. [Compatibility](https://docs.gradle.org/current/userguide/compatibility.html) |
| Kotlin Gradle plugin | 2.4.21 | System Gradle embedded Kotlin 2.4.0; `kotlinc` absent | Selected as the latest stable Kotlin Gradle plugin version explicitly supported by the checked Android compatibility table (Kotlin 2.4 requires AGP >=8.5.2); KGP 2.4.21 requires Gradle >=9.9.0. Kotlin 2.5.0 is the latest stable Kotlin release (2026-12-02), but Android/Gradle stable compatibility is not established by the checked docs, so it is not selected. Embedded Gradle Kotlin is not a standalone compiler. [Kotlin releases](https://kotlinlang.org/docs/releases.html), [Android support](https://developer.android.com/build/kotlin-support), [Gradle compatibility](https://docs.gradle.org/current/userguide/compatibility.html) |
| AGP/Kotlin plugin arrangement | AGP 9 built-in Kotlin, explicit Compose and serialization plugins aligned to KGP | Not configured | AGP 9.0–9.5 default KGP 2.2.10; explicit Compose/serialization Kotlin plugins align KGP. KSP must suit AGP/KGP. [Built-in Kotlin](https://developer.android.com/build/migrate-to-built-in-kotlin), [KSP migration](https://developer.android.com/build/migrate-to-ksp) |
| Compose compiler / BOM | Compose compiler plugin matches Kotlin 2.4.21; Compose BOM 2026.12.00 | No target build | Compiler plugin version follows Kotlin compiler; BOM snapshot listed stable 2026.12.00. [Compiler](https://developer.android.com/develop/ui/compose/compiler), [BOM](https://developer.android.com/develop/ui/compose/bom) |
| AndroidX UI/navigation/lifecycle | Material3 1.5.0; Navigation 2.10.2; Lifecycle 2.11.1 | No target build | Date-bounded stable AndroidX snapshot. [AndroidX versions](https://developer.android.com/jetpack/androidx/versions) |
| Hilt | Dagger Hilt 2.61; AndroidX extension 1.4.0 | No target build | Follow official Gradle setup and choose KSP configuration compatible with AGP/KGP. [Hilt setup](https://dagger.dev/hilt/gradle-setup) |
| KSP | 2.3.15 | No KSP installed/configured | Release accepts KGP >=2.2.10 and Gradle >=8.13; supports AGP 9 built-in Kotlin. Verify exact plugin combination by resolution. [KSP releases](https://github.com/google/ksp/releases), [migration](https://developer.android.com/build/migrate-to-ksp) |
| Coroutines | 1.11.0 | No target dependency | Current release snapshot. [Releases](https://github.com/Kotlin/kotlinx.coroutines/releases) |
| Kotlin Serialization | compiler plugin 2.4.21; JSON runtime 1.13.0 | No target dependency | Runtime independently versioned and based on Kotlin 2.4.10; plugin must match KGP 2.4.21. [Releases](https://github.com/Kotlin/kotlinx.serialization/releases), [Kotlin serialization](https://kotlinlang.org/docs/serialization.html) |
| Retrofit / OkHttp | Retrofit 3.0.0 + OkHttp 5.5.1 candidate | No target dependency | Retrofit 3.0 release notes state OkHttp 4.12 baseline. Confirm Retrofit 3 + OkHttp 5 via resolution/contract tests; fallback to compatible OkHttp 4.12 line if needed. [Retrofit releases](https://github.com/square/retrofit/releases), [OkHttp](https://github.com/square/okhttp/blob/master/README.md) |
| MockWebServer | MockWebServer3 5.5.1 candidate | No target dependency | Aligns with OkHttp 5.5.1 family; verify test artifact resolution with chosen networking stack. [OkHttp](https://github.com/square/okhttp/blob/master/README.md) |
| Room / DataStore / Paging / WorkManager | Room 2.8.5, DataStore 1.3.0, Paging 3.5.3, WorkManager 2.12.0 — conditional | Not installed/configured | Add only when authorized feature scope proves need. [AndroidX versions](https://developer.android.com/jetpack/androidx/versions) |
| Coil | 3.7.0 — defer to reader scope | Not installed/configured | Add only when reader feature is authorized. [Coil releases](https://github.com/coil-kt/coil/releases) |

Versions are a source-dated planning snapshot, not evidence that target dependencies resolve, sync, compile, or build. No project dependency or Android platform package was intentionally installed, and no build was run; see the SDK CLI incident below for the command-line tool's unexpected bootstrap side effect.

## Identity, module and configuration

- One `:app` module; namespace and pro application ID `dev.devdigi.inkscroller`.
- Flavors preserve `dev` suffix `.dev` (`dev.devdigi.inkscroller.dev`), `staging` suffix `.stg`, and `pro` with the unsuffixed base ID.
- Proposed package boundaries: `dev.devdigi.inkscroller.core` (design, network, config, navigation, common state) and `dev.devdigi.inkscroller.feature.<feature>/{presentation,domain,data}`. Keep the initial shell small; do not create Gradle submodules.
- Initial source shape: `app/src/main/kotlin/dev/devdigi/inkscroller/{app,core/designsystem,core/network,core/config,core/navigation,core/di,feature/shell/presentation}` with `app/src/test/` for JVM tests and `app/src/androidTest/` for platform/Compose tests. Create only the `app` module; feature packages are boundaries, not mandatory layers of empty classes.
- Flavor-specific non-secret base URL configuration only. Do not commit private URLs or credentials; `local.properties` remains ignored/local.
- Firebase registration/provisioning is owner-controlled. Keep per-flavor config outside source; WU1 defines a clear config/auth-token boundary but does not copy Firebase JSON or accidentally enable login.
- No signing configuration or credentials are part of WU1 scaffolding unless separately authorized.

## Ordered implementation route (after separate authorization)

1. **Preflight:** owner accepts WU0 and authorizes WU1; confirm toolchain pins, Android Studio/emulator availability, app registrations and exact DEV host authorization. Resolve Retrofit/OkHttp/KSP compatibility.
2. **Build skeleton:** wrapper 9.9.4, AGP/Kotlin plugins, Version Catalog, single `:app` module, flavors and IDs; verify manifest/application IDs.
3. **Minimal shell:** clean package boundaries, minimal Hilt graph, Compose/Material3 theme with InkScroller tokens and Cinematic Canvas direction, navigation shell. No catalogue/detail functionality.
4. **Networking boundary:** typed Retrofit contracts, OkHttp with bounded connect/read/call timeouts, coroutine cancellation propagation, Kotlin Serialization DTOs, safe typed error mapping, and flavor config. No client-side Jikan wait/dependency.
5. **Deterministic tests:** flavor/env resolution, DTO/error mapping, timeout/cancellation against local MockWebServer3, shell/theme/navigation and manifest checks.
6. **Remote smoke last:** only after explicit authorization for the exact host, issue `GET /ping` and `GET /ready` without credentials if none are required. Capture observed output; no retries/loops. No health request is authorized by this plan now.

### INK-272 resilience boundary

INK-272 remains **OPEN (owner-directed; no Jira lookup)**. Client enforces bounded OkHttp connect/read/call timeouts, cancellation, and recoverable loading/error UI. It must not add a client-side Jikan dependency or wait. These controls improve client resilience; they cannot guarantee the backend will not delay a response and do not resolve the backend issue. INK-271 also remains OPEN; initial cache miss needs loading/recoverable error/empty states without backend modification.

## Verification plan and proposed gates

No WU1 gate has run. The commands below are proposed for the authorized WU1 implementation, not results from this planning task.

| Verification | Proposed command / method | Contract |
|---|---|---|
| Toolchain | `./gradlew --version` | Wrapper resolves the selected Gradle and runs on JDK 17. |
| Local quality | `./gradlew :app:lintDevDebug :app:testDevDebugUnitTest :app:assembleDevDebug` | Dev flavor lint, deterministic JVM tests and debug assemble pass. |
| Instrumentation | `./gradlew :app:connectedDevDebugAndroidTest` | Run only if a suitable local emulator/device is available; shell, theme, navigation and flavor manifest checks. |
| Formatting | Pin and document a formatter/version before implementation; exact gate TBD by owner/toolchain approval. | Do not invent a formatter version or imply a gate has run. |
| Network tests | JVM tests using fake local MockWebServer3 | No internet; assert DTO/error mapping, timeout and coroutine cancellation. |
| Remote health | Separate explicitly authorized request to exact DEV host | `GET /ping`, `GET /ready`; no credentials if not required, no retry loop, record output. Not an automated test. |

## WU1 acceptance checklist

- [ ] Dev debug assembles; unit tests and lint are green.
- [ ] Instrumentation shell tests are green when emulator/device is available.
- [ ] Flavor application IDs are verified, including `dev.devdigi.inkscroller.dev`.
- [ ] Network behavior tests use a fake server, bounded timeouts, cancellation and safe error mapping.
- [ ] Exact DEV `GET /ping` and `/ready` smoke is separately authorized and observed.
- [ ] No catalogue/detail/full-feature implementation; no private URL, credential, Firebase config, or signing material committed.
- [ ] Exact Git diff is reviewed and safe first-commit boundary honored.

## Safe first-commit boundary (no commit now)

Include only reviewed wrapper/scripts/config, Version Catalog, intentionally authored `.gitignore`, README, manifest, minimal Compose/Hilt shell and tests. Exclude `.atl/` generated registry/cache; all `.idea/` until shared settings are explicitly reviewed (especially `caches`, `workspace.xml`, `.iml`); `local.properties`; Firebase config; signing keys/properties; build outputs; private URLs/tokens. No commit is made as part of this plan.

## Governance and observed environment

Target has no root `AGENTS.md` or OpenSpec conventions. `.atl/` is described by its registry as autogenerated; leave it unchanged. `.idea/` was newly observed and remains unreviewed; leave it untouched. Project-local governance starts with intentionally authored `.gitignore` and README; do not add an instruction file without separate authorization.

Local read-only observations: OpenJDK/Javac 17.0.20.1; `JAVA_HOME` unset; system Gradle 9.7.1 (embedded Kotlin 2.4.0, not standalone compiler); `kotlinc` absent; SDK at `$HOME/Android/Sdk`; `ANDROID_HOME` and `ANDROID_SDK_ROOT` unset; platforms 33/34/35/36/36.1 (platform 37 is not installed although an API 37 system image is); build-tools 30.0.3/35.0.0/36.0.0/36.1.0/37.0.0; emulator 37.3.10; API 37 Google Play x86_64 image and command-line tools present. Target has no wrapper or app. Android Studio version was not checked. `minSdk` and `targetSdk` are not yet approved/derived: preserve the reference `minSdk` if source evidence supports it, and set `targetSdk` under owner/release policy after checking installed and published SDK needs. If selected current dependencies require platform 37/37.1, plan its separate authorized install; no Android platform package install was authorized or performed here.

**SDK CLI incident:** an old SDK Manager `--list_installed` invocation unexpectedly downloaded/unpacked an Android CLI replacement in the SDK directory and reported itself deprecated. No rollback was attempted. Subsequent read-only Git checks found only target untracked `.atl/`, `.idea/`, `docs/`, and `odd/`, with no tracked changes; backend remained clean. Do not run SDK Manager/Android CLI again for this task.

## Explicitly out of scope

No Android source/build/app creation, intentional Android platform/dependency package installation, build, Jira query, backend/DEV request, Flutter/backend modification, credential/signing inspection, commit, push, deployment, or remote repository creation. The SDK CLI auto-bootstrap side effect is disclosed above. WU1 remains unstarted until owner acceptance and separate authorization.


## Adopted template baseline

Decision recorded on 2026-12-14.

The DevDigi Android template v1.0.0 was adopted from
commit 9fd660c770ff321ae2d84c7b6476ea5686b92462.

The historical compatibility matrix above is retained
as planning evidence. The active baseline is:

- AGP 9.1.0.
- Gradle Wrapper 9.3.1.
- Kotlin/Compose plugin 2.4.10.
- Compose BOM 2026.06.00.
- JDK 17.
- minSdk 24, compileSdk 36, targetSdk 36.
- ODD instead of OpenSpec.

Neutral template build and lint passed.
InkScroller DEV debug build and lint passed.
The JVM test task reported NO-SOURCE.
The instrumentation APK compiled but was not executed.

Additional dependencies must be verified against this
baseline before adoption. Do not upgrade the entire
toolchain without a demonstrated compatibility need.


## Adopted toolchain modernization — 2026-12-16

This record supersedes the earlier template toolchain pins
where explicitly stated:

- AGP 9.1.1.
- compileSdk 37.0 (Gradle compileSdk = 37).
- targetSdk 36 and minSdk 24 preserved.
- Gradle 9.3.1 and Kotlin 2.4.10 preserved.
- Gradle daemon Java 25; compilation toolchain Java 17.
- Retrofit and serialization converter 3.0.0.
- OkHttp and MockWebServer3 5.5.1.
- Kotlin Serialization 1.11.0.

Reason: OkHttp 5.5.1 requires compileSdk 37.
Owner elected to modernize the installed SDK rather than
retain the validated OkHttp 4.12.1 fallback.

DEV build, lint, AAR metadata, JVM compatibility test
and instrumentation APK compilation passed.

See odd/tasks/wu1-native-foundation.md for the full
validation record and remaining gates.


## Active toolchain and checksum reconciliation — WU1.4E

The earlier compatibility matrix and adopted-template sections
are historical planning/validation records. The current owner-
reported product tuple is AGP 9.1.1, Gradle Wrapper 9.9.4,
Kotlin 2.4.10, Compose BOM 2026.06.00, Java 25 launcher/daemon/
Kotlin toolchain, Java source/target 17, compileSdk/targetSdk 37
and minSdk 24. Owner reports 89/89 tasks passing and verified
wrapper distribution/JAR checksums. The current distribution
checksum property is recorded in `gradle/wrapper/gradle-wrapper.properties`;
the JAR digest and exact owner-reported WU1.4E evidence are in
`odd/tasks/wu1-native-foundation.md`. Older Gradle 9.3.1, JDK 17
toolchain and targetSdk 36 entries remain historical, not current.

## WU1.4I — Dependency injection revision

The owner approved Koin instead of Hilt.

Koin 4.2.2 is the candidate runtime dependency.
Remove Hilt and its currently exclusive KSP configuration.
Retain all other toolchain and dependency pins.

Earlier Hilt and KSP records describe historical baselines.
See ADR-001 for the current decision.

DEV dependency resolution, AAR metadata, build, lint,
15 JVM tests and 2 physical-device instrumentation tests
passed on 2026-12-16. See WU1.4I in the ODD task record.
MR !3 integrated into develop on 2026-12-16; see the ODD integration record.
