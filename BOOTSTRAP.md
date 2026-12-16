# InkScroller Android Adoption Checklist

The durable repository decisions are maintained in
[repository-engineering.md](docs/repository-engineering.md).

## Completed adoption

- [x] Repository name and product identity.
- [x] Project-owner decision authority.
- [x] Native Kotlin and Jetpack Compose stack.
- [x] Android application ID and namespace.
- [x] DEV, STAGING and PRO flavors.
- [x] Product SDK and toolchain configuration.
- [x] ODD development workflow.
- [x] DEV build, lint and JVM validation.
- [x] Initial repository privacy and Gitleaks checks.
- [x] Private Git commit email.
- [x] Initial local commit.

## Remaining publication decisions

- [x] Accept the proprietary license inherited from the original Flutter client.
- [x] Create and verify the public repository topology.
- [x] Activate and verify private reporting configuration.
- [ ] Complete end-to-end private reporting testing (explicitly deferred by owner).
- [x] Configure and verify GitLab-to-GitHub mirroring.
- [x] Enforce and verify branch protections.
- [x] Record publication acceptance and evidence.

- [ ] Verify the first protected-branch merge and subsequent mirror synchronization.

## Deferred engineering work

- [ ] Validate Compose previews and runtime accessibility.
- [ ] Execute connected instrumentation tests.
- [ ] Validate STAGING and PRO environments.
- [ ] Verify optional AI integration.
- [ ] Implement CI and release controls in their approved work units.

Deferred engineering work must not be reported as completed
by the repository-publication checkpoint.

Close this checklist when the publication decisions have
been accepted and recorded.
