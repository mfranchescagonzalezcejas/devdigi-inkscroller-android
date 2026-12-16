# WU1.5 — Navigation contract and initial shell

Source baseline: Flutter `baa6e304748c6a0dcbc9586d229eafa172a91334`.
Native baseline: `98fddf7113e648a7bd184cae43043053b9c6cf3b`.

Source inspection: `lib/core/router/{app_routes,app_router,redirect_notifier}.dart`,
`lib/features/navigation/presentation/pages/main_scaffold.dart`, `lib/flutter_app.dart`,
and `lib/l10n/app_{en,es}.arb`. See also feature-parity-matrix.md.

| Flutter route | Native typed key | Scope |
| --- | --- | --- |
| `/` | Home | Shell root |
| `/explore` | Explore | Shell root |
| `/library` | Library | Shell root |
| `/profile` | Profile | Shell root |
| `/login` | Login | Auth, WU2 |
| `/register` | Register | Auth, WU2 |
| `/verify-email` | VerifyEmail | Auth, WU2 |
| `/settings` | Settings | Secondary |
| `/about` | About | Secondary |
| `/manga/:mangaId` | MangaDetail(mangaId) | Secondary |
| `/manga/:mangaId/chapter/:chapterId` | Reader(mangaId, chapterId) | Reader |

Only the four root destinations are registered in this initial NavHost.
The other seven keys are reserved contracts, not functioning screens or external deep links.
Search and user-library remain in-screen behavior, not independent routes.
Pass stable IDs, not complete entities; detail repository loading and external-chapter reader
handling remain feature work. Do not expose implicit external intent filters yet.

Flutter uses four indexed-stack branches; selecting the active branch requests its initial
location. The native root-only candidate saves/restores state on tab changes, uses singleTop,
and makes a root reselect a no-op. Child-stack reset, state restoration across recreation,
and deeper back behavior require subsequent tests. Native back from a non-Home root returns Home.

Flutter auth redirect contract: guests may use the four roots (protected route list is empty);
guests on verification go to login; verified users on login/register/verify go Home;
unverified authenticated users go to verification except register and verify themselves.
Firebase auth changes and email-not-verified backend responses trigger reevaluation.
No auth enforcement, fake authenticated state or Firebase setup is introduced here.

First visual candidate: system theme, safe drawing insets, opaque floating surface on compact
widths and side rail when available width >=600dp and height >=240dp. These are provisional
layout thresholds for review, not permanent design approval. Keep the 16dp margins and 28dp
radius tokens, allow navigation labels to wrap and avoid fixed height. The opaque treatment
is intentional until translucent contrast and blur cost are evaluated. Original Flutter uses
an alpha/blur bar, active/inactive icon variants and a fixed reference height; exact appearance,
keyboard navigation, large text/landscape fit and adaptive behavior are still acceptance gates.
The four outline icons are original provisional vectors, not Flutter asset parity. English and
Spanish labels match Flutter. All placeholder screens are explicitly non-functional and use no DI/network.
Each root has eight shell preview configurations independent of NavController or services.

Acceptance to complete after local build: device navigation tests, visual review and user
approval, state restoration and accessibility, remaining route activation plan, ODD and MR.
No changes to the Flutter client, backend, Firebase, signing, production release or Gradle pins.

## Initial shell validation

DEV build and lint passed after the non-translatable
app_name resource correction.

All 18 JVM and 8 connected instrumentation tests passed.
The owner reported 11 successful manual checks covering
phone themes, orientation, navigation, selected-tab
retention, TalkBack and enlarged text.

Expanded/tablet rendering, navigation keyboard focus and
automated Activity recreation remain unverified.

Real feature content restoration and child-stack behavior
must be tested when those destinations are implemented.

See the ODD task for evidence and acceptance limitations.
