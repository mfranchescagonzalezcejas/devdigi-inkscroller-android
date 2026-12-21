# INK-275 / WU1 - Native Android foundation

## Objective

Create the native Android foundation using the DevDigi
Android template and the accepted InkScroller migration plan.

## Authorization

Date: 2026-12-14.

WU0 accepted and WU1 authorized by the project owner.

DEV GET /ping and GET /ready are authorized exclusively
against the previously approved DEV endpoint.

## Template provenance

Repository:
https://github.com/mfranchescagonzalezcejas/devdigi-template-android

Version: v1.0.0

Commit: 9fd660c770ff321ae2d84c7b6476ea5686b92462

## Workflow decisions

- Use ODD task records.
- Preserve WU0 documents and evidence.
- Do not import the upstream OpenSpec configuration or history.
- Preserve the template's engineering contract and review guidance.
- Verify optional Gentle AI integration separately.
- OpenCode Go is not required.
- Preserve the template toolchain for initial validation.
- Reconcile the previous WU1 dependency proposal before expansion.

## Work plan

- [x] WU1.1 Template adoption and ODD governance.
- [x] WU1.2 Repository bootstrap and product identity.
- [x] WU1.3 Build foundation and flavors (DEV build compatibility; STAGING/PROD validation remains pending).
- [x] WU1.4 Cinematic Canvas design system (owner accepted through WU1.4K; advanced accessibility transferred to WU3 / INK-277).
- [x] WU1.5 Application shell and navigation (MR !5 integrated; tablet, navigation keyboard focus and automated Activity recreation transferred to WU3 / INK-277).
- [x] WU1.6 Networking foundation (MR !6 integrated; documented STAGING/PRO and timeout/cancellation limitations remain deferred).
- [x] WU1.7 Quality gates and DEV health validation (owner-accepted operational evidence).
- [ ] WU1.8 Review and closeout (historical operational evidence accepted; documentation MR !31 still needs green ordinary CI and manual human review).

WU1.1–WU1.7 foundation acceptance is complete. WU1.8 operational
evidence is accepted; the remaining WU1 closeout gate recorded here
is ordinary CI and manual human review of documentation MR !31.

## Constraints

- No changes to Flutter or backend repositories.
- No production or infrastructure changes.
- No credential or signing-material access.
- No commits, pushes or publication.
- No full feature implementation before WU2.
- Preserve INK-271 and INK-272 as open issues.

## Verification

Template adoption prepared from the pinned Git tree.
Build and dependency compatibility remain unverified.
Record actual validation results before acceptance.


## Template and product identity validation

Date: 2026-12-14.

Neutral template validation:

- Gradle Wrapper 9.3.1 and JDK 17: PASS.
- assembleDebug: PASS.
- lintDebug: PASS.
- testDebugUnitTest: NO-SOURCE.
- Neutral APK generated: 11595247 bytes.

Product adaptation:

- Namespace: dev.devdigi.inkscroller.
- DEV application ID: dev.devdigi.inkscroller.dev.
- STAGING suffix: .stg.
- PROD: unsuffixed application ID.
- minSdk 24, compileSdk 36, targetSdk 36.
- DEV debug build and lint tasks: PASS.
- DEV JVM test task: successful, no tests yet.
- DEV instrumentation APK compilation: PASS.
- APK identity and SDK levels: PASS.

The template dependency versions remain unchanged.
The earlier WU1 dependency matrix is historical planning
evidence and is not the active build configuration.

Version code 1 and version name 1.0 are local starter
placeholders only, not authorized release versions.

No instrumented test execution or device installation.
STAGING and PROD builds remain unverified.
Repository bootstrap decisions remain in progress.


## Bootstrap reconciliation

- Adopted template toolchain recorded in WU1 plan.
- Engineering contract reconciled with current decisions.
- Canonical validation commands target DEV.
- Deprecated Compose test rule migrated to v2.
- Instrumentation APK compilation and DEV lint passed.
- Instrumented tests have not executed.
- Security contact, license and publication decisions remain open.
- Gentle AI integration and hook policy remain pending.


## WU1.3A — Architecture dependencies

Declared versions:

- Lifecycle and ViewModel Compose: 2.10.0.
- Navigation Compose: 2.9.8.
- Kotlin Coroutines Android and Test: 1.10.2.

The validated template toolchain remains unchanged.
Newer AndroidX versions requiring a newer compileSdk
or AGP are not adopted in this step.

Validation:

- AAR metadata compatibility check: PASS.
- DEV debug assembly: PASS.
- DEV lint: PASS.
- DEV JVM test task: successful; functional tests pending.
- DEV instrumentation APK compilation: PASS.

Effective dependency versions require review of
the dependencyInsight output before final acceptance.

No feature implementation, device installation,
backend request or infrastructure change.


## WU1.3A — Effective dependency review

Runtime dependencyInsight confirmed:

- Lifecycle Runtime Compose: 2.10.0.
- Lifecycle ViewModel Compose: 2.10.0.
- Navigation Compose: 2.9.8.
- Coroutines Android and Core: 1.10.2.

Selected runtime versions match declared versions.
WU1.3A accepted at build compatibility level.

## WU1.3B — Hilt and KSP

Declared versions:

- Dagger Hilt: 2.60.1.
- Hilt Compiler: 2.60.1.
- KSP: 2.3.10.

Changes:

- Added Hilt and KSP through the Version Catalog.
- Registered InkScrollerApplication with HiltAndroidApp.
- Configured MainActivity with AndroidEntryPoint.
- Preserved built-in Kotlin and the template toolchain.

Validation:

- AAR metadata: PASS.
- DEV debug build: PASS.
- DEV lint: PASS.
- DEV JVM test task: successful.
- DEV instrumentation APK compilation: PASS.
- Generated Hilt application, activity and component
  source files verified.

Effective dependency review remains pending.
Runtime injection has not been tested on a device.
No functional DI modules or ViewModels added.


## WU1.3B — Effective dependency review

- Hilt and Dagger: 2.60.1.
- Kotlin stdlib: 2.4.10.
- Lifecycle Runtime Compose: 2.10.0.
- Hilt/KSP code generation: PASS.
- Runtime injection remains unverified.

## Development environment modernization

Date: 2026-12-14.

- Android Studio Rabbit 3 updated through AUR.
- Installed package: 2026.2.3.6-1.
- Gradle Wrapper: 9.3.1.
- Gradle Daemon JVM requirement: Java 25 LTS.
- Java/Kotlin compilation toolchain: Java 17.
- Global system Java remains Java 17.
- Full offline rebuild with Java 25: PASS.
- All 86 build tasks executed.
- Hilt/KSP generation and lint: PASS.
- Instrumentation APK compilation: PASS.
- JVM test task: NO-SOURCE.

Project-level daemon criteria:

- gradle/gradle-daemon-jvm.properties.
- toolchainVersion=25.
- No machine-specific paths or vendor restriction.
- No JDK download URLs configured.
- Java 17 launcher to Java 25 daemon selection: PASS.
- DEV build, lint and instrumentation compilation: PASS.

No device installation or instrumented test execution.
No changes to production, infrastructure or signing.


## WU1.3C — Networking dependency closeout

Date: 2026-12-16.

Initial configuration:
- AGP 9.1.0, compileSdk 36, OkHttp 5.5.1.
- AAR metadata rejected OkHttp 5.5.1 because it requires API 37.

Validated fallback:
- OkHttp and MockWebServer 4.12.1.
- DEV assembly, lint, JVM compatibility test and
  instrumentation APK compilation: PASS.

Adopted modernization:
- AGP 9.1.1.
- Android SDK Platform 37.0, revision 2.
- compileSdk 37, targetSdk 36, minSdk 24.
- Gradle Wrapper 9.3.1 unchanged.
- Java 25.0.4.1 launcher; Java 25 daemon criteria.
- Java/Kotlin compilation toolchain 17 unchanged.
- Kotlin and compiler plugins 2.4.10 unchanged.
- Retrofit and serialization converter 3.0.0.
- OkHttp and MockWebServer3 5.5.1.
- Kotlin Serialization JSON 1.11.0.
- Effective Okio 3.18.1.
- Effective Kotlin stdlib 2.4.10.
- Previous Lifecycle, Navigation, Coroutines, Hilt and
  KSP declarations preserved.

Verification:
- AAR metadata: PASS.
- DEV quality gates: PASS, 88 of 89 tasks executed.
- Build duration: 48 seconds.
- JVM compatibility test: 1 passed, 0 failed,
  0 errors, 0 skipped.
- Retrofit/OkHttp/Kotlin Serialization interoperability
  verified against a local MockWebServer.
- DEV instrumentation APK compilation: PASS.
- Runtime and unit-test dependency trees reviewed.
- No unresolved dependencies reported.

Known warning:
- SDK XML version 4 encountered by a processor supporting
  versions up to 3. Non-blocking in observed validation.
- Do not upgrade unrelated tooling solely to remove it.

Acceptance boundary:
- WU1.3C local compatibility gates: PASS.
- WU1.3 DEV foundation complete.
- Production networking implementation remains WU1.6.
- Device execution, Hilt runtime validation and STAGING/PROD
  validation remain pending.
- No remote API request, installation, commit, push,
  deployment or publication.
- Flutter and backend remain unchanged.

Next: WU1.4 — Cinematic Canvas Design System.


## WU1.4A / WU1.4B — Cinematic Canvas design system

Status: OWNER-ACCEPTED through WU1.4K. This historical implementation-stage status is superseded by the later integrated acceptance below; its evidence is retained.

Reference evidence was read from the pinned Flutter commit
`baa6e304748c6a0dcbc9586d229eafa172a91334` (design tokens,
layout, theme, tests and `design/DESIGN.md`). The deprecated
`design/pencil/inkscroller.pen` was not used.

Decisions and discrepancies:
- Kept implemented score Gold `#FFC107` distinct from editorial
  Ember Gold `#F4C95D` and its light translation `#C99A2E`.
- Kept implemented gradient endpoints `#0F766E` → `#1E40AF`
  as legacy tokens, distinct from DESIGN.md's `#80D5CB` →
  `#5DA9E9` brand gradient. No button gradient is applied.
- Preserved implemented surfaces, light roles, glass opacity,
  spacing and typography; added 40dp only as editorial spacing.
- Material 3 color mappings use role-appropriate readable
  foregrounds rather than the Flutter theme's fixed foreground
  behavior. Semantic surface, accent, score, gold and outline
  roles remain available outside ColorScheme.
- At WU1.4B, Plus Jakarta Sans was not bundled; WU1.4D resolves
  that gap with the official static font files at a pinned commit
  under SIL OFL 1.1. No font download dependency or runtime
  network access was introduced.
- Contrast assertions cover selected text/background pairs only;
  this stage did not claim device rendering or full accessibility
  verification. Advanced accessibility is transferred to WU3 / INK-277.

Implemented scope: source tokens, light/dark palettes and Material
3 mappings, local Plus Jakarta Sans font family, typography,
spacing/dimensions/shapes, gradient endpoint definitions,
default-dark `InkScrollerTheme`, light/dark compact/expanded/scaled
previews and MainActivity theme integration.

Files changed:
- `app/src/main/java/dev/devdigi/inkscroller/MainActivity.kt`
- `app/src/main/java/dev/devdigi/inkscroller/core/designsystem/DesignTokens.kt`
- `app/src/main/java/dev/devdigi/inkscroller/core/designsystem/InkTypography.kt`
- `app/src/main/java/dev/devdigi/inkscroller/core/designsystem/InkScrollerTheme.kt`
- `app/src/main/java/dev/devdigi/inkscroller/core/designsystem/InkThemePreviews.kt`
- `app/src/test/java/dev/devdigi/inkscroller/core/designsystem/DesignSystemTokensTest.kt`
- `app/src/main/res/font/plus_jakarta_sans_regular.ttf`
- `app/src/main/res/font/plus_jakarta_sans_medium.ttf`
- `app/src/main/res/font/plus_jakarta_sans_semibold.ttf`
- `app/src/main/res/font/plus_jakarta_sans_bold.ttf`
- `app/src/main/assets/fonts/OFL.txt`
- `docs/migration/design-system-inventory.md`
- `odd/tasks/wu1-native-foundation.md`

Deterministic JVM tests were added for exact source colors,
palette mappings, spacing/dimension invariants, typography values
and selected text contrast. Per authorization, no Gradle build,
lint, test, instrumentation compile or device check was run at this stage.
WU1.4C DEV assembly, lint,
instrumentation APK compilation and five JVM tests were reported
passed by the owner; they were not repeated. The last observed
wrapper distribution is Gradle 9.9.4 (despite older 9.3.1
historical entries); `distributionSha256Sum` is absent from
`gradle/wrapper/gradle-wrapper.properties` and was not added.
Previously reported warnings remain: SDK XML version 4 is newer
than a processor's supported version 3, and Gradle reports
deprecation warnings. Neither warning was addressed. Protected build,
dependency, SDK and Java configuration were not modified; the
Flutter reference repository was read-only.


## WU1.4D — Bounded corrections

Status: OWNER-ACCEPTED through WU1.4K. This historical implementation-stage status is superseded by the later integrated acceptance below; its evidence is retained.

Font provenance: official https://github.com/tokotype/PlusJakartaSans,
release 2.7.1, commit `489ca9f6588fcf460c8c2fe1ec70c3d610363c98`.
The static Regular, Medium, SemiBold and Bold files were fetched
from `fonts/ttf/` at that commit, checked as TrueType files and
SHA-256 verified before copying. The exact upstream file names,
hashes and distribution paths are recorded in
`docs/migration/design-system-inventory.md`. Original SIL OFL 1.1
is packaged at `app/src/main/assets/fonts/OFL.txt`.

Theme changes:
- InkTypography now uses local `R.font` resources with explicit
  400/500/600/700 weights; size, weight and line-height values
  remain source-derived. No downloadable-font dependency or
  runtime network request is present.
- Active InkSemanticColors are exposed with a composition local
  and `MaterialTheme.inkSemanticColors` accessor.
- Material action, container, surface, inverse, error and outline
  roles are explicitly mapped. Contrast assertions cover selected
  light/dark text and action pairs, including the dark-on-coral
  adaptation needed for readable light-theme destructive actions.
- Shared dimension/spacing tokens are used in theme shape values
  and previews; controls retain 48dp minimum height. No fixed
  phone viewport constraint was added.
- Previews show both themes, compact (360dp) and expanded (840dp)
  widths, scaled text, typography, tonal surface hierarchy,
  buttons, selected/disabled examples and local fake copy without
  DI or network. This becomes the baseline preview checklist for
  future screen/component previews.

Validation constraints: no Gradle build, lint or test was run for
WU1.4D itself. WU1.4C gates are owner-reported PASS: DEV assembly, lint,
instrumentation APK compilation and five JVM tests. The historical owner
validation commands were `./gradlew :app:assembleDevDebug`,
`./gradlew :app:lintDevDebug`,
`./gradlew :app:testDevDebugUnitTest`, and
`./gradlew :app:assembleDevDebugAndroidTest`. Later WU1.4K
integration evidence covers these DEV/instrumentation gates. Device
rendering and full accessibility validation were separate/not claimed
at this stage; advanced accessibility is transferred to WU3 / INK-277.


## WU1.4E — Owner-reported validation and active toolchain reconciliation

Owner-reported acceptance evidence (not rerun during WU1.4F):
- Gradle Wrapper 9.9.4; AGP 9.1.1; Kotlin 2.4.10.
- Java 25 launcher, daemon and Kotlin compilation toolchain;
  Java source/target compatibility 17.
- compileSdk 37, targetSdk 37, minSdk 24.
- 89/89 Gradle tasks succeeded; five JVM tests passed.
- APK inspection verified four packaged Plus Jakarta Sans
  resources and the OFL license.
- Owner reported the wrapper distribution and JAR checksums
  verified. The current wrapper property is
  `distributionSha256Sum=b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b`;
  the inspected wrapper JAR SHA-256 is
  `621008afc4f5d59357fcf06ffa644dd5aade5e091bdc363742710445f73cdaf8`.

The WU1.4D note that `distributionSha256Sum` was absent records
the earlier inventory state and is superseded by this current
owner-reported WU1.4E evidence. No wrapper or toolchain file was
changed in WU1.4F. Older Gradle 9.3.1 and SDK 36 values remain
historical only. The previously reported SDK XML version 4
processor warning and Gradle deprecation warnings remain known.


## WU1.4F — Accessible Cinematic Canvas design system

Status: OWNER-ACCEPTED through WU1.4K. This historical implementation-stage status is superseded by the later integrated acceptance below; its evidence is retained.

Brand, surface, score, gold and gradient source tokens remain
unchanged. ColorScheme roles now use accessible functional
foregrounds separately from brand fills. Dark readable secondary
text is `#B0B7BD`, error foreground `#FF8994`, and functional
outline/focus `#899395`. Light readable secondary is `#425254`,
action foreground `#095B54`, brand action fill `#2FAFA3`, error
foreground `#8E2336`, readable gold `#735000`, and functional
outline/focus `#566C69`. Light brand-fill content uses `#061314`;
dark brand-fill content uses `#080F10`. Material ColorScheme
primary, secondary, tertiary and error roles, all on-colors,
containers, surface variants/levels, inverse roles and outlines
were explicitly mapped. Surface tint is transparent because
tonal surface depth is already defined by the layered palette.

Contrast calculations and preferred-target exceptions are
documented in `docs/migration/design-system-inventory.md`.
Deterministic JVM coverage now includes all opaque role/surface
combinations, action/container pairs, Glass alpha composition,
selected-state and button state-layer composites, 15 standard
Material typography roles, font-family consistency and 48dp target
invariants. Prefer the 12sp label-medium and 13sp body-small roles
for metadata; standard label-small remains 11sp, and the 10sp
compact token is reserved for intentionally dense, nonessential
content.

Previews include Dark/Light, narrow/compact/expanded, landscape,
normal/200% font scale, primary/secondary buttons, errors/success,
selected/disabled/focus, outline, readable metadata/rating and
surface hierarchy using local preview content. Future screen and
component accessibility requirements and deferred Reader
requirements are recorded in the design-system inventory.

No Gradle build, lint, test or device check was run at the WU1.4F
stage. The later WU1.4K integrated acceptance records the DEV and
instrumentation gates plus 7/7 manual checks and 8/8 previews.
Advanced accessibility beyond those recorded checks—including full
conformance, adaptive runtime layout and reduced-motion review—is
transferred to WU3 / INK-277; no complete accessibility claim is made.
Historical command references remain:
`./gradlew :app:assembleDevDebug`,
`./gradlew :app:lintDevDebug`,
`./gradlew :app:testDevDebugUnitTest`, and
`./gradlew :app:assembleDevDebugAndroidTest`. The advanced accessibility
checks listed above are transferred to WU3 / INK-277 by the owner; the
specific WU1.4K manual checks remain accepted evidence.

WU1.4F changed:
- `app/src/main/java/dev/devdigi/inkscroller/core/designsystem/DesignTokens.kt`
- `app/src/main/java/dev/devdigi/inkscroller/core/designsystem/InkTypography.kt`
- `app/src/main/java/dev/devdigi/inkscroller/core/designsystem/InkThemePreviews.kt`
- `app/src/test/java/dev/devdigi/inkscroller/core/designsystem/DesignSystemTokensTest.kt`
- `docs/migration/design-system-inventory.md`
- `docs/repository-engineering.md`
- `docs/migration/wu1-implementation-plan.md`
- `odd/tasks/wu1-native-foundation.md`

Plus Jakarta Sans font resources, OFL license, build files,
wrapper, SDK/Java configuration and MainActivity were not changed.


## WU1.4G — Owner-approved Cinematic Light palette

Status: OWNER-ACCEPTED through WU1.4K. This historical implementation-stage status is superseded by the later integrated acceptance below; its evidence is retained.

The owner explicitly approved the final active Light palette
after interactive comparison and required one shared UI/component
system whose Dark/Light differences are palette-only. The accepted
WU1.4F Dark palette and its existing preview appearance are frozen.
All original Flutter-derived palette values remain available as
historical references.

Active Light surfaces: Void `#FAFAF8`, Stage `#F5F6F4`, Glass
`#EEF1EF`, Card `#FFFFFF`, Card High `#E8EDE9`, Card Highest
`#DFE6E2`, Floating `#E3E9E5`.

Active Light functional roles: primary text `#102324`, secondary
text `#425254`, primary action foreground `#087366`, primary
button fill `#279C91`, button content `#102324`, error `#C02A38`,
success `#087366`, rating `#995400`, functional outline/focus
`#566C69`, disabled container `#E5E9E6`, disabled content
`#89948F`.

Additional palette decisions:
- Material ColorScheme primary/secondary use accessible foreground
  `#087366`, tertiary uses rating `#995400`, and error uses
  `#C02A38`; the corresponding component on-colors remain
  contrast-safe. The custom primary button uses its distinct
  approved fill/content pair `#279C91` / `#102324`.
- Source coral `#D94A5B` is retained historically, not used as an
  enabled Light error fill: neither White (4.13:1) nor `#102324`
  (3.95:1) reaches 4.5:1 on that fill. The active error fill uses
  `#C02A38` with White content.
- The 12% state layer on the approved primary fill yields `#248D84`;
  `#102324` on that transient background is 4.052:1. The existing
  Light primary text token `#061314` is exposed as
  `brandActionPressedContent` (4.697:1). The shared preview Button
  uses it for pressed text only; click/ripple behavior is unchanged.
  Future app-level shared primary buttons must use this on-color
  or another tested treatment during the state layer.
- The approved button fill falls below 3:1 against Glass, Card High,
  Card Highest and Floating. The preview uses a shared 2dp boundary
  modifier on primary, tonal and disabled buttons: Light takes the
  existing primary text `#102324` (4.853:1 against fill); Dark uses
  Transparent because the accepted Dark primary fill already meets
  the boundary threshold. The same modifier is present in both
  palettes; it adds no measurement, shape, layout or theme-conditional
  UI branch.
- Light success uses the approved `#087366`; Dark's new success
  semantic role reuses existing Primary `#80D5CB` (the WU1.4F
  preview color), leaving the accepted Dark preview unchanged.
  Light disabled tokens use `#E5E9E6` / `#89948F`; Dark disabled
  colors equal the existing Material3 on-surface alpha defaults.
- Primary button fill/content are the approved `#279C91` /
  `#102324` (4.853:1). Material ColorScheme `primary` is the
  functional foreground `#087366`, with White on that role-fill
  (5.746:1); it must not be used as text on the brighter button fill.
- Light `#995400` is the rating foreground on opaque surfaces; the
  historical score Gold fill `#FFC107` uses `#102324` content. The
  old coral `#D94A5B`, golds and gradients remain unchanged references.
- The WU1.4F Dark FilledTonalButton preview's Card High `#242B2C`
  against Stage `#0D1516` remains 1.283:1. This preview-only
  exception is preserved under the explicit Dark immutability
  instruction; no application screen currently uses it.
- On the Light alpha-selected background, action/error/rating
  foregrounds do not meet 4.5:1; the shared selected state uses
  `onPrimaryContainer`/primary text instead. Gold-readable
  foreground remains safe on opaque palette surfaces.

Tests were extended for the complete Dark ColorScheme/semantic
snapshot, approved active Light tokens, historical token retention,
Material mappings, opaque/alpha/state contrast and fill boundaries.
The preview still uses one shared content composable for both
themes, 200% font scaling, compact/expanded/narrow/landscape, and
the existing representative states. No Gradle command, lint, test,
device execution, font, dependency or build configuration change
was made at the WU1.4G stage. Later WU1.4K integration evidence
covers the DEV and instrumentation gates; advanced accessibility is
transferred to WU3 / INK-277.

Changed files:
- `app/src/main/java/dev/devdigi/inkscroller/core/designsystem/DesignTokens.kt`
- `app/src/main/java/dev/devdigi/inkscroller/core/designsystem/InkThemePreviews.kt`
- `app/src/test/java/dev/devdigi/inkscroller/core/designsystem/DesignSystemTokensTest.kt`
- `docs/migration/design-system-inventory.md`
- `odd/tasks/wu1-native-foundation.md`

At this implementation stage owner validation remained pending. The
later WU1.4K integrated acceptance covers the DEV and instrumentation
gates and its recorded manual checks; advanced accessibility is
transferred to WU3 / INK-277.
Historical expected commands:
`./gradlew :app:assembleDevDebug`,
`./gradlew :app:lintDevDebug`,
`./gradlew :app:testDevDebugUnitTest`, and
`./gradlew :app:assembleDevDebugAndroidTest`. Advanced accessibility
beyond the recorded WU1.4K checks is transferred to WU3 / INK-277;
no complete accessibility-conformance claim is made here.

WU1.4G changed:
- `app/src/main/java/dev/devdigi/inkscroller/core/designsystem/DesignTokens.kt`
- `app/src/main/java/dev/devdigi/inkscroller/core/designsystem/InkThemePreviews.kt`
- `app/src/test/java/dev/devdigi/inkscroller/core/designsystem/DesignSystemTokensTest.kt`
- `docs/migration/design-system-inventory.md`
- `odd/tasks/wu1-native-foundation.md`

No Dark palette values, font files/license, MainActivity, build or
toolchain configuration, dependencies, or Flutter source were changed.

## WU1.4I — Architecture and dependency revision

Owner authorization: adopt Koin instead of Hilt.

Scope:
- Koin Android initialization and version catalog.
- Remove Hilt and exclusive KSP configuration.
- Preserve all other dependency and toolchain pins.
- Add an Android instrumentation test for Koin context.
- Record ADR-001 and reconcile PUB1 closeout.

Acceptance:
- [x] DEV dependency resolution and AAR metadata.
- [x] DEV build, lint and JVM tests.
- [x] Instrumentation APK compilation.
- [x] Device execution and Koin startup validation.
- [x] Owner review and merge request.

No application feature, design-system, backend, signing,
release or infrastructure change is authorized.

### WU1.4I validation evidence

Date: 2026-12-16.

- Koin version: 4.2.2.
- Gradle: 9.9.4.
- AGP: 9.1.1.
- Kotlin project pin: 2.4.10.
- JDK: 25.0.5.1.
- DEV quality gates: BUILD SUCCESSFUL.
- Gradle tasks: 81/81 executed.
- JVM tests: 15 passed, 0 failures, 0 errors, 0 skipped.
- Instrumentation APK: compiled.
- APK checksums: verified before connected validation.
- Device: Samsung SM-S938B, Android 17 / API 37.
- Connected instrumentation: BUILD SUCCESSFUL.
- starterTextIsVisible: PASS.
- koinProvidesApplicationContext: PASS.
- Total executed tests: 17 passed.

Non-blocking observations:

- Gradle Configuration.setVisible deprecation.
- Project dependency notation deprecation.
- SDK XML version mismatch warning.
- Android Test Services appops command returned 255,
  reporting no UID for androidx.test.services.
  Both instrumentation tests nevertheless passed.

The WU1.4I technical validation is complete for DEV. The pre-integration
status below is superseded by MR !3 integration evidence.

Design-system visual acceptance, broader accessibility,
STAGING/PRO validation, feature dependency graphs and
session scopes remain outside this acceptance.

No application release is implied.

### WU1.4I integration — 2026-12-16

MR !3 merged into develop at `7d807eea84ece44edb967805ebb314880395ae9c`.
The reviewed tree was preserved. Main was unchanged. Local integration evidence
and checksum passed. This supersedes the earlier pending-integration status.

## WU1.4J — Rendered preview review

Owner supplied eight Android Studio renders: compact, expanded, 200% font
scale and landscape in both themes. Visible content rendered with consistent
palettes and typography. Lower content, scrolling, focus and TalkBack could
not be fully evaluated from the cropped static captures.
Source review found that interactiveBoundary was declared but not consumed
by the original preview. The focus sample was only a static label.

## WU1.4K — Reusable components and accessibility

Status: OWNER-ACCEPTED; this closes WU1.4. Advanced accessibility
beyond the recorded checks is transferred to WU3 / INK-277.

Owner authorized this bounded follow-up after the preview review.
Extract primary and secondary text buttons, non-interactive card and surface.
Keep palette values, typography, shapes, normal Stage buttons and dependencies
unchanged. Buttons retain Material 3 semantics and a minimum 48dp target.
Primary boundary is conditional on the supplied opaque surrounding color.
The labelled secondary action preserves its normal tonal appearance; callers
can request a functional boundary if the control shape is essential.
Keyboard focus uses the existing focus color on the surrounding surface;
allow at least 4dp unclipped space. TalkBack focus remains platform-managed.

Acceptance:
- [x] DEV AAR metadata, build, lint and JVM tests.
- [x] Instrumentation APK compilation.
- [x] Device click/disabled/focus and constrained 200% scroll tests.
- [x] Owner verification of visible keyboard focus.
- [x] Individual component preview review.
- [x] Manual TalkBack and landscape scrolling verification.
- [x] Owner review and merge request.

No new dependencies, palette changes, app features, signing or release work.

### WU1.4K validation evidence

Date: 2026-12-16.

Automated validation:

- DEV AAR metadata, build and lint: PASS.
- JVM tests: 18 passed, zero failures, errors or skipped tests.
- Instrumentation APK compilation: PASS.
- Samsung SM-S938B, Android 17 / API 37.
- Connected instrumentation: 6 tests passed.
- Button interactions and disabled semantics: PASS.
- Keyboard focus: PASS.
- Constrained large-text scrolling in both themes: PASS.

Owner-reported manual acceptance:

- Dark scrolling: PASS.
- Light scrolling: PASS.
- Landscape: PASS.
- Enlarged text: PASS.
- Visible keyboard focus: PASS.
- TalkBack control states: PASS.
- TalkBack navigation and activation: PASS.

Total: 24 automated test cases and 7 manual checks passed.

Eight original gallery previews were reviewed in WU1.4J. Owner
reported 8/8 compact individual component previews reviewed during
integration; no advanced accessibility conformance is claimed.

### Artifact recovery and revalidation

The original DEV APK became unavailable in the Gradle output
directory following interactive IDE work. The exact cause
was not independently established.

The regenerated APK had a different SHA-256 digest.
The instrumentation APK retained its original digest.

- Validated staged tree: e512585c1639922e2547b1d603ccf08c0f4abb6b.
- Recovered DEV APK:
  b326f5ca0885f23944131636a79143b7834e3bbeb0ab9f60df541fc00c862168.
- Instrumentation APK:
  5f5aaefd3ec662df7de4b5fe7c663127474f99c2c0cc1beea4e46962b0014974.
- Device revalidation: all 6 instrumentation tests passed.
- Source tree and candidate checksums preserved: PASS.
- Private archive of both validated APKs: PASS.
- Original validation evidence retained.

Manual acceptance refers to the earlier owner-reported
device checks. No new manual execution is claimed.

The Android Test Services appops warning remains
non-blocking for the executed tests.

Future acceptance should use privately retained artifacts,
rather than rely exclusively on temporary build outputs.

No reproducible-build or complete accessibility-conformance
claim is made.

No palette, typography, dependency, signing, release
or infrastructure changes.

This pre-integration status is superseded by the MR !4 acceptance below.

### WU1.4K integration and acceptance — 2026-12-16

MR !4 merged into develop at `98fddf7113e648a7bd184cae43043053b9c6cf3b`.
Reviewed tree `e4d4fa1169aad67c42564d339ea19ad48d91faa3` preserved.
Owner accepted WU1.4: 18 JVM tests, 6 instrumented tests, 7/7 manual
checks and 8/8 individual previews passed; archived recovered APK
revalidation passed.
Original eight gallery previews were previously reviewed. The individual preview result
is owner-reported, not independently inspected. No complete accessibility claim.
Local integration and evidence checksums passed; main unchanged.
This supersedes earlier pending integration and visual acceptance statements.
Advanced accessibility is transferred to WU3 / INK-277; no complete
accessibility-conformance claim is made.

## WU1.5A/B — Source route contract and initial shell candidate

See `docs/migration/wu1-navigation-contract.md` for the pinned Flutter route mapping.
Implement the four typed roots, state-saving navigation options, and a provisional
compact bottom bar / expanded rail with localized labels and placeholder content.
Seven remaining typed keys are not registered or exposed. No fake authentication.
Use existing tokens and dependencies; no new library or feature behavior.

Acceptance:
- [x] Source route inventory and first implementation prepared.
- [x] DEV build, lint and JVM tests.
- [x] Device navigation and regression tests.
- [x] Owner-reported phone visual review and TalkBack.
- [ ] Expanded/tablet review and navigation keyboard focus (not run; transferred to WU3 / INK-277 by owner decision).
- [x] Owner-reported selected-tab restoration after rotation and theme change.
- [ ] Automated Activity recreation (not run; transferred to WU3 / INK-277 by owner decision).
- [ ] Future per-tab content restoration (feature work, after real content exists).
- [x] Owner review and integration (MR !5).

### WU1.5 validation — 2026-12-16

The initial DEV build reached Android Lint with two
MissingTranslation errors for app_name.

Both were resolved by marking the existing brand names
as non-translatable in main, dev and staging resources.
No brand value, navigation code, dependency or lint rule
was changed during recovery.

Automated validation:

- DEV build, AAR metadata and lint: PASS.
- JVM tests: 18/18.
- Samsung SM-S938B, Android 17 / API 37.
- Connected instrumentation: 8/8.
- Four-tab navigation, selection and reselection: PASS.
- Back navigation to Home: PASS.
- Koin and Design System regression tests: PASS.
- Private APK archive and checksum verification: PASS.
- Validated staged tree: eb16fadf9188fd717803c1ea6e6daaf709534176.

Owner-reported manual acceptance:

- Dark and Light portrait: PASS.
- Dark and Light landscape: PASS.
- Navigation without clipping or overlap: PASS.
- Switching between all four tabs: PASS.
- Selected Library tab retained after rotation: PASS.
- Selected tab retained after theme change: PASS.
- Back navigation to Home: PASS.
- TalkBack selected-tab announcement: PASS.
- Navigation with enlarged text: PASS.

Total: 26 automated tests and 11 manual checks passed.

Manual results are owner-reported; screenshots were not
independently inspected for this shell candidate.

Transferred or deferred verification:

- Expanded/tablet rendering and keyboard focus of navigation items: transferred to WU3 / INK-277 by owner decision; not claimed as run.
- Automated Activity recreation: transferred to WU3 / INK-277 by owner decision; not claimed as run.
- Per-tab content state restoration when real features exist.
- Child navigation stacks and secondary destinations.

Only four root destinations are registered. Seven typed
route keys remain reserved for later feature implementation.

The two DesignSystemPreview scroll regression tests are
retained temporarily. Replace them with equivalent tests
of real feature screens when those screens are available.
Token, button interaction and focus tests remain useful.

No full accessibility, feature parity or production
readiness claim is made.

This pre-integration pending status is superseded by the MR !5 integration reconciliation below.

### WU1.5 integration reconciliation — 2026-12-16

MR !5 merged into develop at `864c586011154995904fd0c5a7acdc2c9f0dc9d8`.
Reviewed tree `4c7b04a57803708ff929a6e3626d9d97268913c7` preserved.
26 automated tests and 11 owner-reported manual checks passed.
Recovered local integration evidence and checksums passed; main unchanged.
WU1.5 is accepted. Tablet rendering, navigation keyboard focus and automated
Activity recreation were not run and are transferred to WU3 / INK-277 by the
owner's decision. Real content and child-stack state restoration and secondary
route activation remain feature work. No full parity claim.
This supersedes earlier pending integration status.

## WU1.6 — Network foundation candidate

See `docs/migration/wu1-network-contract.md` for source contracts and decisions.
Implement explicit per-flavor config, HTTPS-only runtime transport, Retrofit,
Kotlin Serialization, lazy Koin graph, health DTOs and safe error mapping.
No external requests in fixture tests, no startup requests or authentication.

Acceptance:
- [x] Source reconciliation and candidate prepared.
- [x] DEV build, lint and offline JVM tests.
- [x] Physical-device startup regression and explicitly configured DEV health probe.
- [x] Owner review and integration (MR !6).

### WU1.6 validation — 2026-12-17

Offline candidate:

- DEV build, AAR metadata and lint: PASS.
- JVM tests: 28/28, including 10 new network foundation tests.
- No dependency pin changes.
- No external API dependency in JVM fixtures.

Configured DEV candidate:

- Host HTTPS ping and readiness: PASS.
- Samsung SM-S938B, Android 17 / API 37.
- Initial device regression: 8/8.
- Initial opt-in live health test: timeout.

Incident and recovery:

The phone was not included in the private reverse-proxy
allowlist. Browser access returned Forbidden.

The owner authorized only the specific development device.
Browser connectivity was restored without exposing DEV
publicly or modifying backend application code.

The configured DEV and instrumentation APKs were retained
privately with verified SHA256 checksums. Temporary Gradle
outputs were no longer available.

The exact archived APKs were installed through ADB and
the single failed live test was executed directly using
AndroidJUnitRunner. Both ping and readiness passed in
a combined test duration of approximately 2.688 seconds.

No Kotlin source changes or rebuild were necessary.

Final acceptance:

- 28 JVM tests passed.
- 8 device regression tests passed.
- 1 recovered opt-in live network test passed.
- 37 distinct automated tests passed across executions.
- Koin runtime resolution and real DEV HTTPS: PASS.
- Validated staged tree: 79a65cef498f260067e130d52f7d8030f89c2c2c.
- Private APK checksums and retained evidence: PASS.

Limitations:

- STAGING and PRO runtime remain unverified.
- Health checks do not establish catalogue or auth parity.
- Real transport timeout and cancellation coverage remains
  incomplete; existing tests cover classification and propagation.
- Ordinary device runs intentionally skip the opt-in live test.
- No Firebase, token handling, feature repositories or
  dynamic private-server sessions are implemented yet.
- Gradle deprecation warnings remain for toolchain review.
- Infrastructure allowlist persistence must be reconciled
  separately in the homelab configuration authority.

No production requests, signing changes, public APK
publication, Flutter changes or backend code changes.

This pre-integration pending status is superseded by the MR !6 integration reconciliation below.

### WU1.6 integration reconciliation — 2026-12-17

MR !6 integrated into develop at `75acba2250d49b7f8997b5485213f73917112b3d`.
Reviewed tree `459118402ff36b33648030d25fe90f4814eb8bb6` preserved.
28 JVM, 8 device regression and one recovered opt-in live test passed.
WU1.6 is owner-approved and integrated; source branch retained; main unchanged.
Local closeout evidence checksums passed. STAGING/PRO, real timeout/cancellation
coverage and auth/feature contracts remain deferred. Homelab allowlist persistence
remains a separate infrastructure reconciliation. This supersedes pending MR status.

## WU1.7A/B — Local ordinary quality gate

See `docs/qa/quality-gates.md`. Add a single owner-operated local entry point,
strict synthetic-tested report validation and private evidence retention.
Preserve the accepted toolchain and application source. No Jenkins deployment,
remote status, credential binding, branch-rule change, device install or release.

Acceptance:
- [x] Local quality contract and candidate prepared.
- [x] Local gate execution and evidence verification.
- [ ] Owner review and integration.
- [ ] Trusted Jenkins integration and status acceptance (WU1.7C-E).

### WU1.7A/B local validation — 2026-12-17

The owner executed the new unified local quality gate
against the fully staged candidate.

Results:

- Source identity and change hygiene: PASS.
- Tracked source Gitleaks scan: PASS.
- Validator synthetic tests: 9/9.
- Android JVM tests: 28/28; no failures, errors or skips.
- DEV AAR metadata, lint and application assembly: PASS.
- DEV instrumentation APK assembly: PASS.
- Gradle offline execution: successful in 7 seconds.
- 84 actionable Gradle tasks: 23 executed, 61 up-to-date.
- Private evidence and both APK archives: verified.
- Application source and dependency pins unchanged.

Validated tree:
baf833b4f8dc6c401a7da8d12db333b41d237bf2.

The 9 Python validator tests are separate from the
28 Android JVM tests.

No fresh device instrumentation or live API validation
was performed in this work unit. WU1.6 device evidence
remains applicable to the unchanged application source.

The local validator is not a trusted execution boundary.
Jenkins isolation, trusted orchestration, credential
separation and remote status publication remain pending.

Owner review and integration remain pending.

### WU1.7A/B integration reconciliation

MR !7 integrated with the reviewed source tree preserved and source branch
retained. The owner-approved merge and private evidence remain recorded locally.
Jenkins is not deployed by that merge.

## WU1.7B.2/B.3 — Local hooks and bounded evidence reuse

Restore the Flutter workflow's deterministic hook layers using Lefthook,
Conventional Commits, Gitleaks and the ordinary Android validator. No GGA,
CodeRabbit, automatic formatting, coverage or AI execution. Add synthetic
policy tests and retain the independent Jenkins trust boundary.

Acceptance: local configuration, policy tests, actual hook behavior and owner
review; no server or release changes. Hook acceptance evidence is kept privately.

### WU1.7B.2/B.3 integration reconciliation — 2026-12-17

MR !8 merged into develop at 7284a7a550872bf88f039a3d0581d9afdf65d1a6.
Reviewed tree 4f7c5717c78e1db3f35ec2afa18857cd97f4b7e2 preserved;
owner accepted, source branch retained, main unchanged. 28 JVM and 20 Python
checks passed; real pre-commit/commit-msg/pre-push and evidence reuse passed.
Notion and repository documentation distinguish Android native and Flutter.

## WU1.7C — isolated CI baseline candidate

- Controller, existing Multibranch and Android agent inventory: 5/5 PASS.
- Toolchain and host capabilities inventoried; agent shares owner UID.
- Synthetic systemd/Bubblewrap isolation and service cleanup: PASS.
- First seed stopped at Bubblewrap remount of /input before candidate execution.
  R2 mounts a dedicated input directory directly read-only; failed logs retained.
- Project-specific cache provisioned from the accepted integrated baseline.
- Fresh isolated offline baseline: PASS; separate JVM, lint and APK evidence.
- Diagnostic worker and launcher staged; exact operational evidence retained privately.
- Jenkins activation, trusted MR transport and independent status authority pending.
- No changes to Music, Flutter, production, signing or remote settings.

The owner-operated diagnostic is not authorization for arbitrary MR execution.
Do not treat candidate-generated logs or checksums as a trusted attestation.

### Observed isolated baseline — 2026-12-17

The corrected R2 bootstrap passed both dependency seeding
and fresh offline Android validation.

| Measurement | Seed | Offline |
| --- | --- | --- |
| Gradle duration | 2m 34s | 2m 18s |
| Tasks executed | 84/84 | 84/84 |
| JVM tests | 28/28 | 28/28 |
| Service memory peak | 4.1G | 3.9G |
| Service swap | 0 | 0 |

Offline Python checks: 9 report tests and 11 hook-policy tests.
Gitleaks, Android Lint, both APK assemblies and APK ZIP structure
validation passed. Cache inventory remained unchanged.
Both temporary services were cleaned up successfully.

The diagnostic validated the previously integrated source
7284a7a550872bf88f039a3d0581d9afdf65d1a6, not this subsequent
infrastructure/documentation candidate as an Android source tree.

The diagnostic worker's Git diff check is not an MR-versus-target
change gate. A trusted MR execution policy, bounded artifact
transport, authorization and external status publication remain
necessary before remote CI activation.

The SDK XML version warning and Gradle deprecation warnings
remain deferred for toolchain review. The read-only dependency
cache is an incubating Gradle feature.

No physical-device tests, live API validation, release signing
or publication were performed.

## WU1.7C.3A — Owner-only offline MR pilot (not deployed)

MR !9 integrated at 02d9107d305e86bac89db943f691d72c10b9dbae; the accepted diagnostic tree and source
branch were preserved. The bounded collector was replayed against the
archived real R2 APKs, JUnit and lint output without rebuilding.

The pilot is a manual controller-owned Inline Pipeline reference
(`ordinary-pilot.groovy`), not Multibranch activation. Only an authenticated
owner with permission to build this exact job may authorize its exact
MR IID, source SHA, target SHA and source tree. The owner ID is trusted
controller configuration, never a build parameter. Author identity alone
is not approval. Require fresh same-project, open non-draft MR metadata;
reject forks, other authors, protected targets and divergent targets.

The trusted coordinator fetches only the fixed GitLab project and MR head
plus develop into a fresh bare object store. It compares all identities,
requires target ancestry, checks the real diff against target and makes a
bounded bundle. Initial text-only scope is app/src ordinary code/resources
and Markdown docs/ODD, regular non-executable changed files, <=1000 changed
lines. Toolchain, wrapper, CI policy, binary assets, links and out-of-scope
changes require separate review/bootstrap. This is a conservative pilot
policy, not a permanent limit on product development.

Only offline execution is supported: no candidate-defined orchestration,
wrapper, seed, backend access, signing or external credentials. The launcher
retains the previously exercised systemd/Bubblewrap limits. Host config
(outside SCM) must provide canonical sdk/jdk/gradle/cache/output_root paths,
existing shared lock paths and cache_manifest_sha256 pinned from the accepted
cache. No personal cache or Music cache. The runner verifies the inventory
before and after execution and confirms cleanup before reading scratch.
Logs are private and capped at 16 MiB. The collector opens only allowed
regular files using directory FDs and NOFOLLOW, rejects links and unexpected
entries, limits individual/total sizes (192 MiB total), independently parses
JUnit/lint and checks APK ZIP structure and CRC with expanded-size bounds.
A new private artifact directory and manifest are written; scratch is removed
on success. Failed scratch may require owner cleanup. Disk scratch itself
has no filesystem quota. This is defense in depth for reviewed candidates,
not execution authority for arbitrary or hostile MRs.

The coordinator returns DIAGNOSTIC_PASS only; status_authorized and
merge_authorized are false. The Inline Pipeline re-fetches MR and develop
metadata before its diagnostic success. Public read API/fetch availability,
Jenkins ACL, trusted deployment identity, Groovy syntax and actual red/green
runtime remain to be verified. No GitLab status writer, required check,
webhook, automatic Multibranch execution or release has been activated.

Local tools/validate now runs 19 contract tests and 8 coordinator tests in
addition to the 20 existing Python tests and Android JVM suite; hook evidence
requires both new logs. Synthetic fixtures test actual Git diffs, stale/invalid
identities, sensitive scope, malformed or linked artifacts, cache integrity,
lock contention, log bounds and timeout. These tests are not a live CI run.

## WU1.7C.3B — Pilot deployment preparation

MR !10's original candidate passed 28 JVM and 47 Python tests; the
archived baseline collector replay verified 13 files (15,543,008 bytes).
The deployment refinement aligns the offline worker with all 47 Python
checks (the additional logs are included in validator-tests.txt) and
records its diagnostic receipt only after scratch cleanup. The pipeline
checks controller-pinned hashes for its trusted deployment manifest and
host config before candidate preparation. These are owner-managed pins,
not signatures or protection from a compromised same-UID host.

Deploy only reviewed integrated code into a private, versioned directory
outside SCM. Install an inline Pilot under DevDigi-InkScroller-CI with
Jenkins disabled and a second INK_CI_ENABLED=NO interlock. No triggers,
credentials, statuses or release configuration. Validate the actual inline
script with Jenkins declarative-linter and read back the stored definition.
Inspect effective access policy before a separate enablement decision;
known-user or synthetic ACL probes alone do not prove exclusive access.

The initial cache is the existing accepted InkScroller-only inventory;
verify it, pin its current manifest and reuse the recorded shared locks.
Do not reseed or compile in this deployment-preparation step. The ordinary
local gate still validates the revised source. Actual isolated positive and
negative MR runs, permission acceptance and remote CI remain pending.

### WU1.7C.3B deployment reconciliation and C.3C acceptance plan

MR !10 integrated at a729386294918c229ebe857ddb237d1160520fd0;
reviewed tree, both commits and source branch preserved. Local gate: 28 JVM
and 47 Python tests; Jenkins linter and disabled Pilot readback passed.
The ACL probe incompatibility was recovered with a read-only observation.
Owner access and denial for the observed non-owner principals were verified;
no permissions were changed. C.3C uses this documentation-only MR as the
reviewed pilot candidate. Expected negative identity rejection and positive
isolated validation must be observed before acceptance; no result is assumed.
Notion and repository documentation remain synchronized by native-client scope.

## WU1.7C — Manual pilot closeout (2026-12-17)

The deployed trusted runner is based on integrated commit
`a729386294918c229ebe857ddb237d1160520fd0`. All three owner-authorized
manual acceptance cases passed their expected outcome.

| Pilot build | Candidate | Jenkins result | Observed duration | Acceptance |
| --- | --- | --- | --- | --- |
| #1 | MR !11, intentionally wrong source SHA | FAILURE | 20.2 s | Identity rejected before compilation |
| #2 | MR !11, exact reviewed source | SUCCESS | 168.1 s | Offline Android validation, private artifacts and cleanup |
| #3 | MR !12, isolated failing JUnit fixture | FAILURE | 213.8 s | Actual JVM task failure, verified in JUnit XML |

Positive source: `2a6b996050e4928a1e1f7e439382f7560941babe`.
Positive tree: `ebb5c995121fa6071256e9c0552fd1dc72de3011`.
Negative fixture source: `f78a14ff195a3c651d1813dc4eb28180d59cf550`.
Negative fixture tree: `260853cba8c08c453678cec091a5ef166fe72db5`.
MR !12 was closed without merge; its branch is retained for traceability
and must never be merged. Its one-time pre-push exception was explicitly
owner-authorized for the synthetic negative control; normal hooks remain.
The failed task was `:app:testDevDebugUnitTest`; the report identified
`CiFailureFixtureTest.intentionalFailure` with the expected assertion marker.

The first activation attempt stopped between armed and enabled readback;
its exact cause was not established. R1 recovered without duplicate builds.
After acceptance the job was restored disabled with INK_CI_ENABLED=NO.
No external status publication, automated discovery, required check, merge
or release authority is granted by the diagnostic receipts.

This closeout records historical evidence against the exact earlier candidate
and does not transfer its Jenkins success to this documentation revision.
The ordinary local gate remains required for publication of this revision.
WU1.7D must separately establish trusted status authority and Multibranch
execution, verify exact source/target binding and distinguish candidate
failures from operational failures. Do not reopen !12 to test status delivery.

## WU1.7D.1 — External status authority contract (not deployed)

WU1.7C closed in develop at 56f5459d9567d93b90fc35ac7a82606379f39cce;
MR !11 integrated, !12 closed without merge and main preserved. The manual
pilot remains disabled. No historical diagnostic receipt grants external
status authority. The installed pilot is unchanged by this work unit.

`ci/jenkins/status_contract.py` provides a pure policy and fixed-project
GitLab transport, with synthetic fixtures only. Use context
`jenkins/inkscroller-mr-gate` and the controller-owned Multibranch MR job.
An explicit note authored by the owner binds project, IID, source, target
and tree; the note ID, ref, build number, exact Jenkins job/URL and a separate
publisher identity must also be bound to the retained attempt. Fetch the
note by exact MR and note ID; edits/deletion, new commits, stale target,
forks and drafts fail closed. Candidate source and author are not approval.

Initial state is running; terminal success requires independently observed
finished Jenkins SUCCESS and the complete controller-verified evidence
contract. A verified Android failure maps to failed; operational failures,
timeouts or aborted runs must not be reported as a successful candidate.
Unclassified terminal non-success maps to canceled. The first operational
acceptance must prove JUnit failure classification; compile/lint classification
is not established by these fixtures. No status is merge authority by itself.

The reader reconciles complete bounded status inventories with a
pipeline-filtered query (the API need not return pipeline_id in each status).
The first attempt requires no competing pipeline for that source/ref; terminal
writes bind the exact current external pipeline/job and publisher. No blind
POST retry; uncertain outcomes require read-only reconciliation. The future
controller must serialize writes, persist the attempt and prevent replay,
perform fresh authorization before and after each transition, authenticate
completed-build records and validate real evidence outside candidate scratch.
The current module cannot establish those facts from arbitrary JSON and must
not be exposed as an operational CLI. Explicit retry/reconciliation of existing
pipelines is pending before general activation.

GitLab statuses are commit-scoped, not target-scoped merge authorizations.
A target change after a status write requires invalidation/revalidation;
check the current target again before merge. No automatic merge or required
pipeline gate until operational acceptance. Controller integration, trusted
transport of build/evidence identity, and credential custody remain pending.
Prefer a dedicated InkScroller project service account with minimum supported
role and bounded token lifetime; verify plan/availability and actual permissions
before creating or binding anything. Never reuse Music or an owner-wide token
in candidate execution. No new credential, GitLab settings, native CI runner,
webhook, pipeline status, Jenkins job or release is created by this unit.

The 26 new fixture tests are included in the local quality gate and the
future deployed worker, giving 73 Python + 28 Android JVM checks. The current
installed pilot still runs its reviewed 47 Python checks. Reuse the sealed
InkScroller dependency cache; no dependency or product source changes.

## WU1.7D.2A — Durable status lifecycle (candidate, not deployed)

MR !13 integrated at `3456b10802b64a1f566f7ede1c3becd9c61a62a7`; reviewed source/tree, branch
and main preserved. D.1 passed 28 JVM and 73 Python local tests, including
26 status contract fixtures. Reuse that acceptance; do not rebuild D.1.

The controller-side `status_coordinator.py` separates intent, POST and readback.
It holds a nonblocking project lock and atomically persists a private journal
with fsync before each POST. A journal is keyed by project/source/ref, with
MR identity, exact binding, attempt ordering, job/pipeline, planned transition
and terminal controller proof digest. It refuses to adopt unknown external
jobs or a conflicting MR lineage. Journal files are bounded and private;
this is not protection against a compromised controller UID.

First attempt requires no existing external pipeline. Retry is explicit,
requires a prior observed terminal attempt, a new owner approval note and
higher exact build number, and uses the retained pipeline ID. Readback must
show a distinct new job and unchanged terminal history. Never retry an
ambiguous POST: restart recovery performs only authenticated reads and
accepts only an exact observed result. A missing or inconsistent result,
revoked authorization or changed proof blocks further publication; unresolved
intents require a separately reviewed operational reconciliation procedure.
An incomplete successful-build proof does not authorize success and leaves
that attempt blocked pending operational resolution. No automatic cancel,
new pipeline or status rewrite is inferred from incomplete evidence.

The coordinator's reader, publisher and authority are trusted interfaces.
The deployment must bind them to authenticated GitLab identities and actual
Jenkins controller records, independent of candidate SCM, and read the
completed build outside its own execution. A private agent receipt or
candidate JSON is not a controller attestation. Synthetic tests exercise
serialization, persistence, uncertain responses, retries, revocation,
competing identities and success/failure/cancellation. Actual GitLab retry
and readback behavior, controller/evidence adapter, terminal failure receipt,
credential custody, Multibranch and real red/green acceptance are pending.
No CLI, live status POST, deployment, dependency seed or policy changes.

The future worker and local gate include the 29 new tests (102 Python plus
28 JVM total at this checkpoint). The existing installed pilot is untouched.
WU1.7F remains planned after D/E under INK-275; its roadmap patch is separate
and no formatting, history scanning or hook hardening is implemented here.

## WU1.7D.2B — Controller observation and evidence replay (not deployed)

MR !14 integrated at `2b34374fe3ac7c034e586a66170ee6e64bd11139`; source/tree and branch preserved.
D.2A local validation: 28 JVM + 102 Python, with 29 coordinator fixtures.

The future runner retains a bounded JVM-failure receipt only after an actual
nonzero service exit and verified service cleanup, input and cache integrity.
Require Gradle's failed JVM task and build failure, exact bounded JUnit XML
inventory with consistent counts, at least one failure/error and no skipped
cases. Read no symlink, hardlink or special file; ignore Gradle binary report
directory without traversal. Preserve failed scratch privately. Failure to
classify remains operational; no false success or automatic retry.

The retained positive artifact collector replays the manifest, JUnit, lint
and APK ZIP checks, and checks Gitleaks, expected Python suites and ordinary
Gradle tasks. The failure verifier replays the failure manifest and XML.
Historical positive/negative pilot artifacts were replayed locally without
rebuilding; historical results never authorize status publication.

`controller_authority.py` provides a fixed-URL authenticated read-only Jenkins
adapter and exact enrollment (MR binding, queue ID, timestamp and deployment
pin). Its private controller root is NOT the agent scratch or checkout. Require
trusted enrollment before execution, then authenticated intake of the sealed
runner evidence, receipt hash and manifest hash; verify actual completed build
and re-read after independent evidence validation. Success without complete
proof is blocked. Only JUnit candidate failure is classified by this unit;
compile/lint failures remain unclassified. Read tokens are injected by trusted
orchestration only; no token provision or binding in this candidate.

The reader and replay logic do not establish provenance of arbitrary JSON.
Actual enrollment creation, authenticated bounded transport/intake, controller
execution, live API readback, lifecycle reconciliation and status publication
remain pending. No CLI, credentials, deployment, Jenkins or GitLab settings
changes. Existing manual pilot is untouched. No historical receipt is promoted.
18 synthetic controller tests extend the local gate and future worker: 120
Python + 28 JVM. Keep 900-second reuse and WU1.7F planned after D/E.

## WU1.7D.2C — Enrollment and authenticated intake contract (not deployed)

MR !15 integrated at `bbc8111f5a13d979074bd1d85dc9bcde4d2271d1`; source/tree and branch preserved.
D.2B local validation: 28 JVM + 120 Python, including 18 authority fixtures.
Historical replay verified 13 positive files / 28 passing JVM tests and
6 negative files / 29 JVM tests with one intentional failure. Historical
artifacts grant no external status authority; do not rebuild or replay again.

The controller-owned enrollment function reads the actual running build via
the existing fixed reader, binds exact MR identity, queue ID, timestamp and
deployment pin and durably records it before dispatch. The caller must first
verify owner authorization and the trusted job. Never enroll from candidate JSON.

The transport contract uses a bounded ZIP_STORED envelope and HMAC-SHA256
under a unique 32-byte ephemeral key per enrolled attempt. Bind the MAC to
exact enrollment, result kind and complete archive bytes. Authenticate before
parsing; reject paths outside the fixed receipt/artifact inventory, duplicates,
links, compression, oversize entries and mismatched manifests. The exporter
replays only retained receipt/artifacts after trusted service cleanup. No
scratch, SCM checkout, credentials or arbitrary files are exported. Independent
controller replay is required before accepting the private retained evidence.
The envelope is capped at 200 MiB; currently buffered in memory, not streamed.

Intake claims an enrolled attempt exactly once, writes bounded private files,
revalidates build/enrollment, then retains the receipt and artifacts before
publishing its local intake record. An interrupted or invalid authenticated
intake stays blocked for explicit operational reconciliation; no implicit retry.
A running build may submit evidence, but only completed Jenkins readback can
confer a verified outcome via ControllerAuthority. The MAC authenticates the
trusted wrapper possessing the key, not arbitrary candidate code or a compromised
agent UID. It does not replace authenticated Jenkins transport or independent
controller authority. The deployment must generate and deliver unique keys
outside the sandbox, keep them out of SCM, logs, arguments and candidate env,
and retire them after the attempt. No real key generation/custody or delivery
channel, CLI, Jenkins deployment, external status or credential binding here.

18 new synthetic tests cover enrollment, positive and JVM-negative intake,
tampering, replay/cross-attempt, interrupted claims, outcome mismatch, archive
bounds, compression, duplicate and unsafe entries. Local/future worker gate:
138 Python + 28 JVM. Current manual pilot untouched. Next: controller/agent
transport wiring, non-operational Multibranch setup and actual readback,
then authorized status acceptance. WU1.7F remains planned after D/E.

## WU1.7D.2E — Bounded authenticated evidence transport (candidate, not deployed)

MR !16 baseline: `eaa0de1101db1d119eb0547d0d8fd91d5ed3be76`.
Synthetic R3R transferred 1 KiB, 64 KiB and 1 MiB with matching SHA-256;
SYNTHETIC exercised positive and JVM-negative authenticated intake with
FakeReader, and BOUNDS transferred 16 MiB + 257 bytes in 17 blocks. The
HMAC length check accepted 200 MiB and rejected zero and 200 MiB + 1 byte.
The full 200 MiB live ZIP transfer and intake have not been tested.
Network congestion during an unrelated rsync transfer was investigated;
no Jenkins configuration change was needed to recover the basic transport.

`evidence_transport.py` stages canonical Base64 blocks (1 MiB decoded)
with a bounded versioned plan published last, whole and per-block SHA-256
and the existing enrollment-bound HMAC. `evidence-transport.groovy` is a
controller-owned helper, not a Jenkinsfile. It validates sizes and order,
reconstructs an exclusive private file and checks an independent readback.
The receiver invokes the existing authenticated intake, never granting
status authority from a transport hash or manifest. Plan/key/paths are
handled only by a separately trusted caller; no secrets are logged or
persisted by these helpers. Incomplete staging is not automatically retried.
The RPC length precheck assumes immutable private staging; it is not a
hard allocation bound against malicious same-UID mutation. Controller
reconstruction uses bounded blocks; Python export and intake still buffer
whole envelopes. Caller-owned deadline, attempt-specific key generation,
delivery, cleanup, deployment pins, isolation, fresh authorization and real
build observation remain necessary before operational wiring. No pilot
activation, Multibranch, GitLab status writes or credentials in this unit.

12 additional transport fixtures extend the future worker and local gate to
150 Python + 28 Android JVM checks. A full local quality gate is required
before publication; historical build results do not authorize this candidate.

## WU1.7D.3 — Automatic ordinary CI, human merge review (candidate, not deployed)

MR !17 integrated at `6c678060c9b8f4e8e7294c353c754c221e6f04e6`;
source `25b018e2969e77900480fe7b8efae3fa48b4066e`, tree
`c2940533d9a7f184c40102a2cab2611b2fb084e1`, branch and main preserved.
D.2E passed 150 Python + 28 JVM, offline lint and debug assembly, plus
synthetic transport probes. No operational CI authority was activated.

Owner decision supersedes the earlier special-note model for future ordinary
CI: eligible MR open/update events should schedule checks automatically.
No manually typed hashes, approval comment or GitLab Approve prerequisite
for running tests or reporting their outcome. `bind_discovered()` derives
identity from fresh trusted MR/branch observations and fetched Git objects,
checks exact selected job/build/URL/agent and existing diff scope. Initially
only owner-authored, same-project, open non-draft MRs targeting develop with
an up-to-date supported source tree are eligible. Forks, unknown authors,
sensitive paths, unsupported topology and stale observations fail closed.
The real dispatcher must enforce source-branch ownership/write policy and
trusted fetch/ACL/isolation before enabling automatic execution. The old
manual diagnostic pilot remains disabled and unchanged.

The status reader no longer fetches owner notes. Binding schema 2 removes
note_id and binds exact source/target/tree, MR, build and separate publisher.
Enrollment still pins actual queue ID, timestamp and deployment. Journal
schema 2 refuses legacy journals without automatic migration or adoption;
retain them for explicit reconciliation. New attempts need increasing build
numbers and explicit controller retry decisions, never blind POST retries.
Fresh eligibility is checked before and after each transition. Candidate
code cannot select its own runtime, publish statuses or authorize merge.

The non-operational Attempt reference creates exclusive enrollment, plans
running without POST, generates a unique 32-byte key for one trusted bridge,
checks eligibility and enrollment again, then calls the existing intake.
No key is persisted here; dropping Python references is not zeroization.
Interrupted attempts remain blocked. Completed proof maps to success,
verified JVM failure to failed, and unclassified failure/abort to canceled.
Existing Coordinator is exercised only with synthetic readers/publisher.
Actual trusted delivery, RPC deadlines, resource caps, staging immutability,
key retirement and full 200 MiB live intake remain unverified.

Merge review is independent: use GitLab Approve, required approvals when
supported by the actual plan, pipeline success and protected branches.
If the tier has only optional approval, owner review is a procedure, not
an enforced approval rule; do not claim a native hard gate. A new source
must be retested; a changed target needs fresh validation and prevention
of stale-green merge, not automatic inheritance of an old commit status.
Current ancestry policy requires rebase for divergent targets. Verify
GitLab external status visibility/merge enforcement before enabling any
required check. No automatic merge or release authorization is introduced.

`multibranch-plan.json` describes desired automatic events and disabled
current configuration, not Jenkins XML. No job creation, indexing, webhook,
credential binding, status publication, GitLab settings or PROD mutation.
176 Python + 28 JVM are the planned local/future-worker inventory: 24 new
orchestration fixtures and two additional contract/coordinator regressions.
Full local quality gate and real red/green/canceled acceptance remain pending.

### WU1.7D.4 — Trusted runner/export adapter and detached Jenkins configuration

The accepted automatic-CI contract is retained. The trusted agent bridge calls
`ordinary_runner.execute` with an exclusive output observer and no evidence key;
a typed JVM failure is returned only after the existing verified failure capture.
Only after the runner returns does the separate export stage receive the ephemeral
key. Existing evidence replay, HMAC, block transport and intake remain authoritative.
The bridge is not a CLI or a protection against a compromised agent UID. Trusted
callers must pin code/config, authenticate runtime and enrollment, enforce an RPC
and process deadline, protect private immutable staging, retire keys and clean up.
Operational failure without verified JVM evidence must not become a candidate failure.

The detached Jenkins test selects same-project MR HEAD, excludes branch/tag/fork
discovery, disables plugin status notifications and hook registration, and uses
an inert sandboxed inline definition. It does not create, save, scan or schedule
any job. `multibranch-disabled-inline.groovy` always fails closed, allocates no agent
and contains no checkout or credential binding. Future configuration requires its
own reviewed deployment, trusted runtime adapter and activation authorization.
The test does not prove live discovery, callback execution or suppression of actual
remote status writes. No real credentials are read or used for these tests.

For merge freshness, the proposed GitLab setting is merge commit with semi-linear
history, automatic rebase at merge disabled, and required successful pipelines
(no skipped-pipeline exception). This preserves merge commits and requires an
up-to-date source. Acceptance must prove external status authority, stale-green
blocking and native approval availability; do not change GitLab settings yet.

10 additional bridge fixtures extend the gate to 186 Python + 28 Android JVM checks.

### WU1.7D.4 — Operational dispatcher and completed-build observer candidate

The accepted transport probe !21 demonstrated real external GitLab running and
canceled transitions on one dedicated-publisher job/pipeline, without tests or
merge authority. Native GitLab runners and Auto DevOps are disabled; the CI
feature is private to allow external pipeline inventory. The Jenkins reader uses
the authenticated internal Docker bridge, preserving the configured public build
URL in status records. No reader token is sent to the public 403 route.

The operational candidate uses a private Jenkins controller spool and a single
trusted host Python service (Docker access is an existing root-equivalent trust
boundary). No new network listener, webhook secret or agent publisher token.
The reviewed controller inline definition registers the real MR job/build,
queue ID and timestamp, uses fresh GitLab refs and the exact offline scope,
then calls the existing isolated runner. The host enrolls and publishes running
through the durable Coordinator before dispatch. The agent has no evidence key
until the runner returns. After result readiness, one 32-byte key is generated
in host memory, delivered through private controller/agent files, and retired.
Existing FilePath block transport, HMAC intake and independent evidence replay
are reused. The host observes completed Jenkins results separately; only a
verified success becomes green, a verified JVM failure red, and other completed
non-success canceled. Uncertain API intents are reconciled via GET only.

Deployment is separate: pin exact code/config, create private controller and
agent spool roots, verify Docker UID/ACL, render the reviewed inline template
with the transport class and fixed paths, approve only the exact trusted script
(not blanket sandbox signatures), start the host service, verify discovery and
activate only for bounded acceptance. Never execute an MR Jenkinsfile. The
controller spool is trusted; same-UID compromise is outside this boundary.

Initial acceptance is restricted to same-project owner-authored non-draft MR
HEAD with fresh develop ancestry and approved path scope. The dispatcher selects
fresh candidate refs at registration, not webhook-provided object identity. A
same-SHA repeat is blocked; stale/closed/changed-target attempts or incomplete
success remain fail-closed for reconciliation rather than granting merge authority.
No automatic stale-status invalidation or retention/reaper policy yet. Bound
controller spool to 128 attempts; actual RPC deadlines, full evidence transfer,
restart/cancellation cleanup and effective ACL require operational acceptance.
Native mandatory approval and required pipeline/merge freshness remain separate.
No changes to installed jobs, tokens, production or release authority by this MR.

18 new synthetic runtime/agent/spool tests extend the gate to 204 Python and 28
Android JVM checks. A detached Groovy syntax compile is not execution or CPS
acceptance. The original manual Pilot remains disabled and unchanged.

## WU1.8 operational closeout and INK-276 start plan (2026-12-20)

### Accepted operational closeout

Owner-accepted evidence binds the closeout to develop baseline
`dabefab2029c86a1d8398347b2f4d0002368072e`. MR !30 integrated source
`106840539dc6fe2226a7df7426b723431d1fce0b` / tree
`adb5ba84d59a8e15b6a8b7231c778838e9f15daa`; its external pipeline
`3223422273` succeeded. Maintenance-MR-30 #1 succeeded with 227 Python tests
and 28 JVM tests. The v2 dispatcher deployment, historical enrollment pins,
service persistence after restart (deployment manifest SHA-256
`5094cb8add09269e61543dd53946e8d87964469e6df243635b83b1f2ebb62acf`), MR !28
terminal cancellation, ordinary CI activation, and final SCM indexing are
accepted operational evidence; no accepted build was repeated for this
documentation update.

Jenkins build #1 for MR-28 retains its original `FAILURE`; GitLab's external
pipeline #3220690162 is terminal `canceled`. The Jenkins item was initially
restored enabled. After final SCM indexing reported `SUCCESS`, the later owner
readback confirmed the item as `disabled=true`, `building=false`, and
`queued=false`. Retain the build history and distinguish this later item-state
readback from GitLab's terminal pipeline state. WU1.8 operational evidence does not establish
native mandatory GitLab approval; Spotless/ktlint enforcement, native approval
rules, and automatic-pruning improvements are separate INK-276 follow-ups.
Pipeline success remains mandatory, human review remains manual, and automatic
merges remain prohibited. The final documentary MR is still pending its own
ordinary CI and manual review; no issue-state transition is implied here.

### Subsequent MR !32 integration checkpoint

MR !32 advanced develop to `a4233f92557af7a024843b12f1bb6dbe99c6e7cc`.
The trusted retry authorization implementation and its maintenance evidence
are separate from the historical MR !30 acceptance above.
MR !31 must pass ordinary CI for its reconciled candidate and receive
manual review before final WU1.8 closure.

### INK-276 / WU2 plan (planning only)

Reuse the canonical WU2.x order in `docs/migration/implementation-roadmap.md`
and the contracts in the migration/API matrices. Do not add a new top-level WU
or implement features in this closeout:

1. **WU2.1 — Authentication lifecycle:** auth state, token handling, verified
   state, and lifecycle boundaries.
2. **WU2.2 — Access and preferences:** age/access/content-rating/demographic
   policies and preference dependencies; complete before catalogue work.
3. **WU2.3 — Home and catalogue:** Home, explore, catalogue, and search after
   WU2.1–2.2.
4. **WU2.4 — Manga detail:** detail, chapter lists, and language selection
   after WU2.1–2.2.
5. **WU2.5 — Library and account surfaces:** library, reading progress,
   settings, profile, and account operations after WU2.1–2.2.
6. **WU2.6 — Reader:** reader pages and controls after detail/library
   foundations.
7. **WU2.7 — Cross-cutting parity:** localization, adaptive UI, accessibility,
   About, shared behavior, and parity integration.

Treat the formatter, native approval, and pruning improvements above as
separate technical follow-ups within INK-276, with their own compatibility,
security, retention, and acceptance gates. INK-276 implementation remains
unstarted by this documentation-only delivery.
