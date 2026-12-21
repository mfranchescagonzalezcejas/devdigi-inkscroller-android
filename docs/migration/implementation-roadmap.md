# Android migration roadmap and acceptance gates

WU0 is historical. WU1.4–WU1.6 are owner-accepted and integrated through MRs !4–!6; WU1.7 operational evidence is accepted. WU1.8 historical operational acceptance is recorded on baseline `dabefab2029c86a1d8398347b2f4d0002368072e`. MR !32 subsequently advanced develop to `a4233f92557af7a024843b12f1bb6dbe99c6e7cc`; its documentation MR !31 still requires ordinary CI and manual review. Tablet rendering, navigation keyboard focus, automated Activity recreation, and advanced accessibility were not all executed as WU1 acceptance and are transferred to WU3 / INK-277 by owner decision. INK-276/WU2 remains plan-only; implementation has not started. Its first slice is WU2.1 Authentication lifecycle. For source evidence see [baseline](flutter-baseline.md), [feature parity](feature-parity-matrix.md), [API inventory](api-contract-inventory.md), [design inventory](design-system-inventory.md), [test parity](test-parity-matrix.md), and [architecture proposal](../architecture/android-architecture-proposal.md).

## Work units

| Work unit | Scope | Acceptance gate |
|---|---|---|
| **INK-274 / WU0 — baseline & migration inventory** | Baseline, feature/API/design/test inventories, architecture and staged roadmap. | Accepted WU0 audit; bounded corrections remain documentation only. |
| **INK-275 / WU1 — native Android foundation** | Native project/build foundation, app IDs/flavors, architecture/DI, Compose shell, environment/config boundary, networking foundation, initial tests, local gates, and authorized DEV health smoke. | Owner acceptance recorded through WU1.8 operational evidence; final documentation MR !31 remains subject to ordinary CI and manual human review. See [WU1 task record](../../odd/tasks/wu1-native-foundation.md). |
| **INK-276 / WU2 — full Flutter-to-Kotlin functional migration** | All Android functionality; use WU2.x slices only, never new top-level WU IDs. | Functional parity and compatibility gates across WU2.x; Android must not block client requests on Jikan enrichment. |
| **INK-277 / WU3 — native parity QA & migration compatibility gate** | Cross-feature parity QA, advanced accessibility, and migration compatibility acceptance. Includes transferred tablet rendering, navigation keyboard focus, automated Activity recreation, and WU1 design-system accessibility follow-ups. | Evidence-backed compatibility and owner gate; not a new feature implementation stream. Do not treat transferred or unrun checks as WU1 passes. |
| **INK-278 / WU4 — Jira/GitLab repository governance** | Repository workflow and governance. | Owner-approved governance artifacts and rules. |
| **INK-279 / WU5 — self-hosted server design** | Server design only. | Design review gate before implementation. |
| **INK-280 / WU6 — self-hosted server + integrated web implementation** | Server and integrated web implementation. | Separate implementation acceptance. |
| **INK-281 / WU7 — Android integration with future self-hosted server** | Android integration with the future server. | Separate compatibility/integration acceptance. |

### WU2.x ordering

1. **WU2.1 — Authentication lifecycle:** authentication lifecycle, token handling, and verified state.
2. **WU2.2 — Access and preferences:** age/access/content-rating/demographic policies and preference dependencies.
3. **WU2.3 — Home and catalogue:** Home, catalogue, explore, and search, only after WU2.1–2.2.
4. **WU2.4 — Manga detail:** manga detail, chapter lists, and language selection, after WU2.1–2.2.
5. **WU2.5 — Library and account surfaces:** library, reading progress, settings, profile, and account operations, after WU2.1–2.2.
6. **WU2.6 — Reader:** reader pages, reader controls, and reading progress integration, after detail and library foundations.
7. **WU2.7 — Cross-cutting parity:** localization, adaptive UI, accessibility, About, shared behavior, and parity integration across features.

These seven named slices are subdivisions of canonical INK-276/WU2, not additional Jira work units. WU1 remains the separate native shell/networking foundation; WU3 remains only the parity QA/compatibility gate, not feature implementation.

INK-271 and INK-272 remain **OPEN (owner-directed; no Jira lookup)**. Client resilience does not resolve or guarantee backend latency behavior.

Later units are proposed sequencing, not authorized implementation. Re-scope after WU1/WU2 evidence rather than treating this as a fixed commitment.

## Cross-cutting risks and owner decisions

- **INK-271:** remains OPEN (owner-directed; no Jira lookup); initial cache miss gets loading and recoverable error/empty/data states without backend changes.
- **INK-272:** remains OPEN (owner-directed; no Jira lookup); bound client timeouts, cancellation and recoverable UI, with no added client-side wait/dependency on Jikan. This cannot guarantee backend response latency.
- **API/runtime:** backend local route/schema/tests do not prove deployed 1.0.1 behavior. Validate through approved DEV smoke only in WU1; no production assumptions.
- **Library/version selection:** date-bounded official-doc snapshot and compatibility mismatch are documented in the WU1 plan; not build-tested.
- **Security/config:** no secrets or signing materials inspected/copied. Environment credentials and Firebase registration remain owner-controlled.
- **Design:** preserve Cinematic Canvas, Plus Jakarta Sans, dark/light roles, semantic surface depth, spacing, shape, reader contrast and existing English/Spanish localization; adapt rather than use fixed iPhone viewport dimensions.
- **Evidence:** configured tests/CI and source declarations are not execution evidence. Report every actual verification command and result; never imply an unrun test passed.

## Immediate route

1. After WU1.8 closure and owner authorization, begin INK-276 / WU2 with WU2.1 Authentication lifecycle, followed by WU2.2 Access and preferences; preserve the ordering above.
2. Keep feature implementation planning-only until its owner authorization and applicable acceptance criteria are recorded.
3. Keep the transferred WU1 checks in WU3 / INK-277; do not claim automated recreation, tablet rendering, or navigation keyboard focus passed without execution evidence.
