# Security Policy

## Reporting a vulnerability

The proposed private reporting channel is GitHub Private Vulnerability Reporting on the public mirror. Activation and verification are pending. Do not create a public issue or disclose secrets, exploit details, or sensitive evidence in public channels.

Public code publication remains blocked until the private reporting channel is activated and tested.

## Handling reports

Maintainers should acknowledge private reports, limit access to the report, and coordinate a safe resolution. Sanitise logs, screenshots, and reproductions before sharing them. Protect personal and sensitive data throughout investigation and discussion.

If a secret may have been exposed, revoke or rotate it promptly and review related access. Before publication, review Git history as well as current files for accidental disclosure.

## Public-readiness decision

Record publication readiness, residual risks, and private-channel evidence in the [repository engineering contract](docs/repository-engineering.md). Do not treat the proposed reporting channel as operational until configuration and access checks have been recorded.
