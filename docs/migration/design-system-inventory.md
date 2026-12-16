# InkScroller design-system inventory

Port the product's **Cinematic Canvas** identity rather than substituting generic Material defaults. Preserve semantic roles and interaction states, then adapt layout to Android window size, system bars, accessibility and Compose. Exact source evidence is cited below; see [feature parity](feature-parity-matrix.md), [baseline](flutter-baseline.md), and [architecture proposal](../architecture/android-architecture-proposal.md).

## Brand foundations

| Category | Reference evidence and migration direction |
|---|---|
| Identity / surfaces | “Cinematic Canvas”, “Void” atmospheric teal/neutral palette, no pure black; layered void, stage, card and floating surfaces. Preserve semantic roles and avoid flattening surface depth (`lib/core/design/app_colors.dart:1-5,18-37`). |
| Color roles | Teal primary `#80D5CB`, secondary `#4DDCC6`, accent `#5EEAD4`, danger `#FF5A6A`, gold score `#FFC107`; light counterparts exist. Preserve implemented legacy gradient `#0F766E → #1E40AF` separately from the DESIGN.md gradient `#80D5CB → #5DA9E9`; do not apply gradients to primary or authentication buttons. |
| Theme | Light/dark Material 3 themes map semantic colors to canvas/surface/error roles; padded touch targets and themed cards, tabs, buttons, dialogs, snackbars (`lib/core/theme/app_theme.dart:6-10,41-59,61-153,156-224`). Compose should provide matching semantic `ColorScheme`, not copy Flutter implementation verbatim. |
| Typography | Plus Jakarta Sans; display 32/700; titles 22/700 and 18/600; body 14/400, body large 16; labels 11/500 and button label 14/600. Named styles specify line heights 1.2–1.5 (`lib/core/design/app_typography.dart:1-5,12-67,72-119`). Packaged static fonts provide the required 400, 500, 600 and 700 weights under SIL OFL 1.1; see font provenance below. |
| Spacing | 4, 8, 12, 16, 24, 32, 48 scale (`lib/core/design/app_spacing.dart:8-19`). Keep component dimensions separate from spacing tokens. |
| Shapes / sizing | 48dp minimum target; card radius 16, button 12, card padding 16; floating bottom nav 72h, 358w reference, margin 16, radius 28; cover 50×70, radius 4; auth field 16/button 14 (`lib/core/constants/layout.dart:7-16,33-59,60-98`). Treat fixed phone widths/heights as reference values, not Android constraints. |
| Glass / elevation | Floating glass role and 0.75 opacity are named tokens (`app_colors.dart:116-125`); light/dark cards use distinct elevations/shadows (`app_theme.dart:108-115,199-206`). Blur/translucency should be tested for contrast/performance on Android. |

## Components, states and platform adaptation

- Shared components: `lib/core/widgets/{app_top_bar,catalog_tab_bar,tonal_tab_bar,info_list_card,inkscroller_logo_loader,inkscroller_shimmer,offline_banner}.dart`; feature components include manga/cover tiles, chapter tiles/batches, reader controls/settings, home hero carousel, auth forms and profile dialogs. Preserve recognizable shapes, content density and visual hierarchy while replacing widgets with reusable Compose components.
- Required UI state set for each remote surface: initial loading, content, empty, recoverable error/retry, offline/stale content where available, and authorization/verification-specific state. Source examples include shimmer, offline banner, empty/route error and auth verification surfaces. INK-271 requires deliberate cache-miss loading; do not infer its root cause. INK-272 requires no client wait on Jikan.
- Adaptive behavior: source has a 390px max-content-width reference and iPhone reference viewport alongside Android 48dp targets (`layout.dart:11-31`). On Android use available window width and insets; avoid fixed iPhone sizes. Validate portrait/landscape, large screens, split-screen, font scaling, edge-to-edge and system navigation. No runtime adaptive behavior is claimed.
- Accessibility: retain minimum targets, meaningful content descriptions/semantics, focus order, contrast in both themes, scalable text, reduced-motion considerations and reader control discoverability. These are migration acceptance items, not evidence of full reference compliance.
- Localization: English and Spanish ARB resources exist (`lib/l10n/app_en.arb`, `app_es.arb`); inventory key parity and plural/format rules before UI implementation. Do not hard-code copy into Compose.
- Reader preferences: reader mode, language, and per-title override abstractions exist under `features/library/domain/entities/{reader_mode,reading_preferences}.dart`, `.../usecases/resolve_reader_mode.dart` and per-title override repository. Preserve preference precedence and progress affordances in later reader work.

## Asset and verification note

Reference design points to `design/DESIGN.md`; the active editable design reference is `design/designApp`. The deprecated `design/pencil/inkscroller.pen` is not used. No secrets or Firebase configuration values are copied. Token and theme tests are inventoried in [test parity](test-parity-matrix.md). Appearance on actual Android devices remains **NOT VERIFIED**.

## Native Compose foundation and font provenance

Implementation scope is `app/src/main/java/dev/devdigi/inkscroller/core/designsystem/` with `InkScrollerTheme` as the dark-default entry point. `MaterialTheme.inkSemanticColors` exposes active InkScroller-only semantic roles; Material 3 `ColorScheme` continues to provide component roles. Source score Gold, editorial Ember Gold/light translation, legacy implemented gradient, and current DESIGN.md gradient remain separate.

The upstream font source is the official [Tokotype PlusJakartaSans repository](https://github.com/tokotype/PlusJakartaSans), release `2.7.1`, pinned commit `489ca9f6588fcf460c8c2fe1ec70c3d610363c98`.

| Android packaged resource | Upstream path | SHA-256 |
|---|---|---|
| `app/src/main/res/font/plus_jakarta_sans_regular.ttf` | `fonts/ttf/PlusJakartaSans-Regular.ttf` | `6bcfbb10639b8a206b4f8a0a1a29459e7255b1481c95e20d587dd1f1a4b24646` |
| `app/src/main/res/font/plus_jakarta_sans_medium.ttf` | `fonts/ttf/PlusJakartaSans-Medium.ttf` | `8e60a920af7fcc9d9e2768aaa51c8595a1c72a9ff3da87c216a319023158ebf2` |
| `app/src/main/res/font/plus_jakarta_sans_semibold.ttf` | `fonts/ttf/PlusJakartaSans-SemiBold.ttf` | `de75ddb3917c5a3f2b7d0cd65fcf63795710f2e1fd944199a73a01731e66fd43` |
| `app/src/main/res/font/plus_jakarta_sans_bold.ttf` | `fonts/ttf/PlusJakartaSans-Bold.ttf` | `14972f80fb151f32fb7129c6ad1893f6dd2a9d8bac30c40508c99e7f289b6682` |

The upstream `OFL.txt` is retained as `app/src/main/assets/fonts/OFL.txt` and packaged with the font resources. At WU1.4D, the then-inspected Gradle 9.9.4 wrapper properties lacked `distributionSha256Sum`; WU1.4E later records the owner-reported verified checksum and current properties. Wrapper configuration was not changed in WU1.4F. Prior owner validation reported a non-blocking SDK XML version 4 processor warning and Gradle deprecation warnings; neither was addressed by changing the validated toolchain.

Material 3 action/text roles are explicitly mapped to InkScroller colors and covered by deterministic contrast assertions. Dark's WU1.4F values remain accepted and unchanged. The owner-approved WU1.4G Light palette replaces only active Light role/surface values; all original Flutter-derived colors and WU1.4F values remain documented history. Functional outlines/focus use `#899395` (Dark) and `#566C69` (Light); original outline tokens remain historical/decorative only. The No-Line Rule remains a visual preference: add a visible boundary or focus ring when needed for access.

## Accessibility contract for future Compose UI

- Maintain at least 48dp × 48dp interactive targets; pair icon-only controls with meaningful TalkBack labels, roles and state descriptions.
- Preserve logical traversal/focus order and visible keyboard/accessibility focus. Never convey status by color alone.
- Provide accessible loading, empty, error, offline, success and disabled states. Disabled appearance is not evaluated against enabled-text contrast targets.
- Adapt to phones, tablets, landscape and split-screen; support system font scaling and validate at 200%. Avoid fixed-height text containers.
- Respect reduced-motion preferences. Provide opaque/tonal alternatives when translucent surfaces reduce legibility.
- Keep route/state orchestration separate from stateless screen composables when screens are introduced. Previews use deterministic fixtures only, never Firebase, Hilt, production ViewModels or network calls.
- Future visual component/screen previews cover Dark and Light, compact and expanded widths, narrow and representative landscape layouts, normal and 200% font scale, primary/secondary actions, error/success, selected/disabled/focus states, functional outline, readable metadata/rating badges and surface/semantic foreground examples.

## Future Reader accessibility requirements (deferred)

Reader work must evaluate Dark and Light reading modes, optional sepia for text-only content, optional high contrast, reading brightness controls, adjustable novel typography, accessible immersive controls, independent reading preferences and preservation of manga artwork colors without forced transformations. None of these Reader features is implemented in WU1.4F.

## WU1.4F contrast evidence

Ratios use WCAG relative luminance in linearized sRGB. Foreground minima below are measured over every corresponding opaque semantic surface, without rounding into a pass. Normal text requires 4.5:1; essential non-text outline/focus requires 3:1.

| Role / worst opaque pair | Prior mapping | Accessible mapping | Threshold / result |
|---|---:|---:|---|
| Dark primary text on Floating `#333A3C` | `#E2E4E6` / 9.095:1 | `#E2E4E6` / 9.095:1 | 4.5:1 PASS; preferred 7:1 PASS |
| Dark secondary text on Floating `#333A3C` | `#888D93` / 3.466:1 | `#B0B7BD` / 5.717:1 | 4.5:1 PASS; preferred 5.5:1 PASS |
| Dark functional outline on Floating | legacy `#3E4947` / 1.242:1 | `#899395` / 3.683:1 | 3:1 PASS |
| Light secondary text on Card High `#C1D7D2` | `#5B6769` / 3.878:1 | `#425254` / 5.423:1 | 4.5:1 PASS; preferred 5.5:1 exception |
| Light primary text on Card High `#C1D7D2` | `#061314` / 12.528:1 | `#061314` / 12.528:1 | 4.5:1 PASS; preferred 7:1 PASS |
| Light primary action foreground on Card High | brand fill `#2FAFA3` used as text / 1.789:1 | `#095B54` / 5.280:1 | 4.5:1 PASS |
| Light secondary teal on Card High | brand `#4DDCC6` used as text / 1.125:1 | `#095B54` / 5.280:1 | 4.5:1 PASS; brand teal retained as fill |
| Light score text on Card High | gold fill `#FFC107` used as text / 1.080:1 | `#735000` / 4.839:1 | 4.5:1 PASS; use `#061314` on gold fill |
| Light error text on Card High | `#D94A5B` / 2.739:1 | `#8E2336` / 5.695:1 | 4.5:1 PASS |
| Light functional outline on Card High | `#7F918E` / 2.194:1 | `#566C69` / 3.717:1 | 3:1 PASS |

Functional foregrounds are not automatically the content color for their similarly named brand fill. Direct pairings `#095B54` on `#2FAFA3` (2.952:1), `#735000` on score Gold `#FFC107` (4.479:1), `#735000` on light Ember Gold `#C99A2E` (2.832:1), and `#8E2336` on coral fill `#D94A5B` (2.079:1) are not used. Their explicit semantic fill-content colors are `#061314`, which pass on the corresponding fills. In Dark, same-color text/fill pairings such as `#FFC107` on itself or `#FF8994` on coral `#FF5A6A` are likewise prohibited; use the explicit `#080F10` fill content. The JVM suite guards both the failing combinations and their valid on-colors.

Selected composited checks: Dark Glass at 75% over Stage yields secondary text 9.133:1; Light Glass at 75% over Stage yields secondary text 6.154:1. A 16% Dark primary selection layer over Card High yields primary text 7.834:1 and secondary 4.924:1; the latter passes 4.5:1 but is below the preferred 5.5:1 target. A 16% Light brand-action selection layer over Card High yields primary text 11.415:1, secondary 4.941:1, action text 4.811:1 and focus outline 3.387:1. The light score foreground `#735000` on that tinted selection is 4.409:1 and is not an allowed pairing; use the selection on-color `#061314` instead (11.415:1). Gold-readable foregrounds are intended for opaque semantic surfaces, while gold fills use their high-contrast on-colors. Brand-button content and 12% state-layer composites are checked separately in JVM tests. These calculated palette results are not rendered-device or complete accessibility verification.

## WU1.4G — Owner-approved active Light palette

The owner approved this Light palette after interactive comparison. It supersedes WU1.4F's active Light mapping only; the original Flutter tokens and all effective WU1.4F Dark mappings remain unchanged.

| Role | Active Light value |
|---|---:|
| Void / Stage / Glass | `#FAFAF8` / `#F5F6F4` / `#EEF1EF` |
| Card / Card High / Card Highest / Floating | `#FFFFFF` / `#E8EDE9` / `#DFE6E2` / `#E3E9E5` |
| Primary / secondary text | `#102324` / `#425254` |
| Primary action foreground / primary button fill / content | `#087366` / `#279C91` / `#102324` |
| Error / success / rating foreground | `#C02A38` / `#087366` / `#995400` |
| Functional outline / focus | `#566C69` |
| Disabled container / content | `#E5E9E6` / `#89948F` |

Other Light role decisions derived from this palette and the WU1.4F contract:
- Material `ColorScheme.primary` and `secondary` use readable action foreground `#087366`; `tertiary` uses rating foreground `#995400`; `error` uses `#C02A38`. Their on-colors are White for those ColorScheme fills; the custom primary button uses its distinct approved `#279C91` fill and `#102324` content.
- `primaryContainer`, `secondaryContainer`, `tertiaryContainer` and `errorContainer` map to Card High `#E8EDE9`. Their on-colors are the matching accessible primary, rating or error foregrounds. Surface containers map to Void/Glass/Card/Card High/Card Highest; surface tint remains transparent.
- Inverse roles retain WU1.4F values: Light inverse uses Dark Card `#1A2122`, Dark primary text `#E2E4E6` and the original teal `inversePrimary` `#80D5CB`; Dark inverse uses the existing Light Void/text mapping. Scrim remains Void. `surfaceBright` maps to Card and `surfaceDim` to Stage. No new inverse/scrim colors are introduced.
- Success and accent use `#087366`. Historical secondary teal `#4DDCC6`, score Gold `#FFC107`, Ember Gold `#C99A2E`, old coral `#D94A5B`, legacy gradients and prior Light tokens remain preserved as references. Historical secondary fill uses primary text `#102324` as its on-color.
- The active destructive fill uses `#C02A38` with White content (5.786:1). Historical coral `#D94A5B` is retained but not used as an enabled fill: White on it is 4.13:1 and `#102324` is 3.95:1, both below 4.5:1.
- Light `editorialGoldForeground` retains WU1.4F's `#735000`; Light score foreground is the approved `#995400`. Historical gold fills use `#102324` content. On an alpha-tinted selected state, use the selection on-color `#102324`, not the gold foreground.
- A 12% state layer using approved Light primary-button content `#102324` over its fill composites to `#248D84`; that same text on the composite is 4.052:1. Existing Light text `#061314` is exposed as `brandActionPressedContent` and reaches 4.697:1. The shared preview Button switches only its pressed text color to this palette role; click/ripple behavior and structure stay unchanged. Future app-level shared primary buttons must apply this on-color (or another tested treatment) during the state layer.
- The approved primary fill is below 3:1 against Glass (2.954), Card High (2.835), Card Highest (2.649) and Floating (2.728). The preview/shared-component contract uses one 2dp `interactiveBoundary`: Light uses primary text `#102324` (4.853:1 against fill; at least 12.85:1 against the opaque surface set), while Dark uses Transparent because its primary fill already exceeds 3:1 against Dark surfaces. The same modifier is present in both palette modes; there is no Light-only UI tree, shape or layout. Focus remains the separate functional outline `#566C69`; it must sit over an opaque surrounding surface, not directly on the `#279C91` fill (1.669:1).
- The accepted Dark FilledTonalButton preview remains immutable: Card High `#242B2C` against Stage `#0D1516` is 1.283:1. This is a preview-only inherited exception; no application screen currently uses it. Do not silently change the accepted Dark palette in WU1.4G.

Independent WCAG sRGB contrast checks over the seven active opaque Light surfaces give minima: primary text 12.854:1, secondary text 6.450:1, action/success 4.530:1, error 4.561:1, rating 4.570:1, functional outline 4.421:1. A 75% Light Glass composite over Stage is `#F0F2F0`; secondary text is 7.272:1 and outline 4.984:1. A 16% primary selection overlay over Card High is `#C9E0DB`; primary text is 11.778:1, secondary text 5.910:1 and outline 4.051:1. Action/error/rating foregrounds are below 4.5:1 on that translucent selected background, so selected content must use `onPrimaryContainer`/primary text. Light approved tonal/button boundaries use the shared interactive border treatment; Dark is intentionally unchanged. Disabled content is exempt from enabled-text contrast targets but retains disabled color and semantics.

## WU1.4J/K — Rendered review and reusable component implementation

Eight rendered previews were supplied by the owner. Visible content preserved
both palettes and the shared structure. Cropped screenshots do not prove full
scroll reachability, keyboard focus or TalkBack behavior.

Correction to WU1.4G evidence: the published original preview defined and tested
the boundary token but did not actually consume it in the button. WU1.4K
introduces shared InkPrimaryButton, InkSecondaryButton, InkCard and InkSurface.
The primary button applies a 2dp functional border only when its fill is below
3:1 against the actual opaque surrounding color; pass the composited color
when using a translucent surface. The text-labelled secondary button retains
the accepted tonal style by default and supports an explicit boundary when
shape identification is needed. This is not a blanket contrast claim for
arbitrary backgrounds. Focus is interaction-driven and draws a ring over the
surrounding surface; leave at least 4dp unclipped around the control.
The original Dark and Light color tokens and typography are unchanged.

Per-component previews cover both themes, compact/expanded widths and 200%
font scale. The full gallery retains all eight configurations including
landscape. Connected tests target clicks, disabled semantics, keyboard focus
and scroll reachability with large text in both themes. Actual visual focus,
TalkBack and landscape review remain separate manual gates. No claim of
complete accessibility conformance is made.

### WU1.4K validation

DEV build and lint passed. All 18 JVM tests and 6 connected
instrumentation tests passed.

The owner reported successful manual verification of
Dark/Light scrolling, landscape, enlarged text, visible focus,
TalkBack states and TalkBack navigation.

The original eight gallery renders have been reviewed.
Individual component preview review remains pending.

A regenerated DEV APK passed all six instrumentation tests
again without source changes. Both validated APKs were
retained privately outside the temporary build directory.

See the ODD task for artifact identity and limitations.
No complete accessibility-conformance claim is made.

### WU1.4K final acceptance — 2026-12-16

Owner reported PASS for all four individual compact components in both themes (8/8).
MR !4 integrated the reviewed tree into develop at `98fddf7113e648a7bd184cae43043053b9c6cf3b`.
This supersedes the earlier pending individual-preview and integration status.
The acceptance is scoped to the tested foundation, not future feature screens.
