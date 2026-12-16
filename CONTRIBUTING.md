# Contributing

## Start with the work

Significant work should start with an issue that explains the problem and avoids duplicates. Keep changes focused. GitLab is the intended canonical repository, with GitHub as its downstream mirror.

## Prepare a change

- Use Conventional Commits when commits are created.
- Link the related issue in a small, focused GitLab merge request.
- Include relevant tests or other validation evidence.
- Follow the adopted [repository engineering contract](docs/repository-engineering.md) for canonical quality and change-governance evidence.
- Update documentation when behavior, decisions, or contributor guidance changes.
- Call out security or privacy impact, including when there is none.

## Review and completion

Request review, address feedback, and keep the pull request understandable without unrelated changes.

A change is done when its issue is linked when applicable, scope is focused, evidence is recorded, documentation is current, security and privacy are considered, and required review is complete.

## Repository workflow

Use `develop` as the integration branch and `main` for accepted
release-oriented baselines. Create focused work branches from
the appropriate base.

Direct pushes and force pushes to protected branches are not
part of the intended workflow. Remote enforcement is pending
PUB1 completion.

Submit changes through GitLab. Do not develop independently
on the GitHub mirror.
