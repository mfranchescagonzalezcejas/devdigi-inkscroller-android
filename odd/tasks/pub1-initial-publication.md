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
- [ ] Enforce and verify branch protection.
- [ ] Publish approved history and verify remote commit identity.
- [ ] Record owner acceptance.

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

Remote security reporting and enforcement remain pending.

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
