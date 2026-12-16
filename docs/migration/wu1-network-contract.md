# WU1.6 — Network foundation candidate

Pinned source: Flutter `baa6e304748c6a0dcbc9586d229eafa172a91334`, backend develop
`e1ac1a27145a6c92180e8db01288abdd4aff1269`, native `864c586011154995904fd0c5a7acdc2c9f0dc9d8`.
See api-contract-inventory.md for feature-specific differences. Inspected Flutter Dio client,
API endpoints, environment/flavor entrypoints, and backend health and exception handlers.
Source compatibility target, not a deployed runtime verification.

- GET /ping: {"ok":true}; GET /ready: 200 {"ready":true,"database":"ok"}; readiness failures 503.
- Standard errors use error/detail; middleware may return detail only, and FastAPI validation
  may return an array in detail. Upstream rate limit can be HTTP 503 with error=rate_limited.
  HTTP 403 email_not_verified has a distinct classification. Do not log raw bodies.
- Flutter sends a token when available for /users, /manga and /chapters. Guest and verified
  authentication contracts are deferred to WU2. No token handling, Firebase or auth retries here.
- Flutter has 60s timeouts and cross-URL fallback. Native proposal uses 10s connect, 20s read/write,
  25s call, no application fallback, no automatic redirects or connection-failure retry.
  These are candidate bounds; no claim that all protocol-level follow-ups are disabled.
  Cancellation propagates; real transport cancellation and timeout behavior require more testing.
- DEV/STAGING/PRO each receive a separate build environment variable:
  INKSCROLLER_DEV_API_BASE_URL, INKSCROLLER_STAGING_API_BASE_URL, INKSCROLLER_PRO_API_BASE_URL.
  No committed default or cross-flavor fallback. Missing configuration fails on network graph
  resolution, not on application startup. Never use these variables for credentials or tokens;
  configured URLs are embedded in APKs. Validate configured variants before deployment.
- Root HTTPS origin only; TLS platform defaults; manifest forbids cleartext. JVM loopback
  fixture is an explicit test seam, not a runtime setting. Future private-server sessions
  need their own configuration lifecycle, credential isolation and local-network policy.
- No health request on startup and no production network calls in this unit.
- Health DTOs and typed outcomes only; catalogue, auth, progress, omitted-vs-null request
  semantics and bodyless 204 command contracts are feature work. Error parsing is capped
  for additional parsing only; Retrofit may buffer the full body first.
- No changes to dependency pins or UI. DEV fixture tests are offline; real DEV health
  and device validation are separate acceptance steps. STAGING/PRO runtime unverified.

## Runtime validation — 2026-12-17

DEV build and lint passed. All 28 JVM tests passed,
including 10 network foundation tests.

The opt-in physical-device test resolves HealthClient
through the application Koin graph and validates the real
ping and readiness response contracts.

Initial device regression passed 8/8. The live test
initially timed out while the phone lacked access to
the private reverse-proxy allowlist.

After the owner corrected device authorization, the same
archived configured DEV APKs passed the targeted live
instrumentation test without source changes or rebuilding.

37 distinct automated tests passed across the retained
executions. This is DEV health evidence, not full API parity.

The live test is explicitly opt-in and must not become
an external-service dependency of ordinary CI.

Private addresses and configured APKs are not published.
STAGING/PRO, real cancellation behavior, complete timeout
coverage and feature-specific contracts remain pending.
