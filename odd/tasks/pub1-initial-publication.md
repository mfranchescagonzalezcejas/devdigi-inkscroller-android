# PUB1 - Initial Repository Publication

## Objective

Preserve the native Android migration baseline in a public
canonical GitLab repository with a downstream GitHub mirror.

Related work: INK-273 and INK-275.

## Scope

Repository preparation, governance, privacy, remote topology,
mirroring and branch protections.

Android functionality, dependencies, release signing, deployment
and infrastructure changes are excluded.

## Evidence

- Initial staged files: 53.
- Initial staged-content audit: zero findings.
- Gitleaks: no leaks detected.
- Font license checksum verified.
- Private commit identity verified.
- Initial commit: bdc9a5f5ab95c84630a32ae8e808f0ca94de52ec.
- Initial working tree: clean.
- GitLab and GitHub CLI authentication verified.

## Acceptance

- [x] Preserve initial local checkpoint.
- [x] Complete initial technical publication audit.
- [x] Review governance updates.
- [x] Accept project-level licensing decision.
- [x] Configure and verify private reporting through API.
- [ ] Complete end-to-end private reporting test.
- [x] Create and verify canonical public GitLab repository.
- [x] Create and verify downstream public GitHub mirror.
- [x] Enforce and verify branch protection.
- [x] Publish approved history and verify remote commit identity.
- [x] Record owner acceptance.

## Boundaries

PUB1 does not close WU1.4 or authorize application releases.
No private security report may be copied into public records.

## Flutter governance parity

The original Flutter repository is the reference for product
licensing and established engineering conventions.

The proprietary LICENSE was retrieved from both main and
develop and verified to have identical Git blob identity.

Preserve protected main and develop branches, task-first work,
Conventional Commits, deterministic tests and three environments.

Adapt the implementation of CI, dependency automation and
contribution workflows to the canonical GitLab repository.

Private reporting configuration and remote branch enforcement have been verified. End-to-end report delivery remains deferred.

## Initial publication authorization

- Governance commit: fefec4413d47ace99fe722698333fc636f5884e4.
- GitLab project: 90401187.
- GitHub repository: 1499568427.
- Both public repositories verified empty before publication.
- GitLab CI and GitHub Actions disabled.
- Private vulnerability reporting configuration verified.
- Functional delivery testing explicitly deferred by owner.
- Initial native source publication authorized.

This does not constitute application release acceptance.

## Publication and mirror evidence

Date: 2026-12-16.

- Published baseline:
  e0f029a52bef5d95a14c5586be0582c0316007e3.
- Initial publication to GitLab main and develop: PASS.
- Initial publication secret scan: no leaks detected.
- SSH mirror 4191323: finished, no reported error.
- Writable GitHub deploy key 173479368: verified.
- Divergent-reference preservation: enabled.
- Local, GitLab and GitHub main/develop identity: PASS.
- GitLab protected-branch configuration: PASS.
- GitHub active ruleset 29729123: PASS.
- Source preservation following protection changes: PASS.

## Remaining acceptance checks

- [x] Merge this documentation change through GitLab.
- [x] Verify the new develop commit on the GitHub mirror.
- [x] Promote the accepted baseline to main through a MR.
- [x] Verify final main and develop remote identity.

Private security report delivery testing remains explicitly
deferred under owner authorization.

No application release, Android functionality change,
dependency change or infrastructure change is authorized by PUB1.

## Operational closeout — 2026-12-16

- MR !1 integrated into develop.
- MR !2 promoted the accepted baseline to main.
- Main: 91a525413ced00ecfce92d61002fd24cd9170343.
- Develop: 43a9d815cf4fe5a1a1b55ec51eb97feb06b2ad0b.
- Shared source tree: 8ea34a10d11cbc6ba296fffe38330d9a7968530c.
- Local, GitLab and GitHub reference verification: PASS.
- SSH mirror health and branch protections: PASS.
- Local closeout evidence checksum: PASS.

PUB1 operational acceptance: PASS.

Private report delivery testing and Jenkins integration
remain deferred. No application release is implied.
