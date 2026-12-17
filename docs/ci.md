# InkScroller Android — CI

Scope: native Kotlin/Compose client only. Flutter release maintenance uses
its existing repository and workflow. GitLab project 90401187 is authoritative;
GitHub is the downstream mirror. No release or production CI in this unit.

## WU1.7C: diagnostic baseline

Controller Jenkins 2.580.3 LTS/JDK25 on hp-server-2; existing victus-android
SSH agent has one exclusive executor. GitLab Branch Source and Inline Pipeline
are available. No InkScroller job has been created or activated. The agent
shares the owner UID; workspaces alone are not a security boundary.

The owner-operated bootstrap executed the accepted integrated develop commit
7284a7a550872bf88f039a3d0581d9afdf65d1a6 (tree
4f7c5717c78e1db3f35ec2afa18857cd97f4b7e2). Seed mode resolves dependencies
with networking enabled ONLY for the reviewed baseline, from a clean Gradle
home without personal configuration. It is not a network allowlist. It must
never be used for unreviewed candidates. Copy only its modules-2 dependency
cache, excluding locks/gc.properties, into a separate project cache. Verify
its inventory and checksums; mount it read-only via GRADLE_RO_DEP_CACHE.
Offline mode uses a new workspace and empty writable Gradle home. No personal
or Music Gradle cache is mounted. Dependency verification/locking beyond this
cache inventory is future work; this is not a supply-chain attestation.

The diagnostic launcher and worker under ci/jenkins reproduce the exercised
namespace and task contract. The first seed failed before the worker started
when remounting the synthetic /input parent. R2 uses a dedicated input directory
with a direct read-only bind, containing only the bundle, worker and hosts fixture.
The original failure is retained privately. Host orchestration is owner-operated and outside
the checkout during execution; these scripts must NOT be loaded from candidate
SCM by Jenkins. The host selects an exact bundle SHA/tree and SDK/JDK/Gradle
paths, provides a new private work directory and trusted input directory, and
holds the existing shared worker locks. The launcher checks systemd limits:
5 GiB high, 6 GiB max, zero swap, 3 CPUs, 512 tasks; 20-minute service runtime.
Bubblewrap isolates PID and, in offline mode, network; hides host home and
Docker sockets, clears environment and mounts SDK/JDK/Gradle read-only.

The baseline diagnostic uses a dedicated disk-backed writable scratch directory
for the already-reviewed source, not a trusted artifact export boundary for
unreviewed MRs. The host verifies JVM XML, lint XML, APK ZIP integrity and the
cache inventory. Evidence and debug APKs remain private. Resource limits are
not a clean-build benchmark or a guarantee of availability for all future builds.

Ordinary tasks: DEV AAR metadata, JVM, lint, application APK and AndroidTest APK.
Python policy/report tests and Gitleaks run offline. No connected tests, backend
requests or release operations are included. The task list mirrors tools/validate;
CI does not rely on the candidate wrapper or local hook evidence.

## Before remote CI activation

- Use a controller-owned pipeline, exact same-project MR and source/target binding,
  explicit trusted execution authorization and independently validated outcomes.
- Reject unreviewed candidates, forks and candidate-defined orchestration.
- Establish bounded and independently verified artifact transport before allowing
  MR execution; do not treat diagnostic scratch or candidate reports as authority.
- Separate project credentials, cache provisioning and status publication.
- Verify failure, unavailable prerequisites, success and cleanup on the real agent.
- Publish statuses only after trusted identity/outcome validation; no automatic merge.

Same-UID sandboxing is defense in depth, not a VM-grade boundary. Use stronger
worker separation before accepting arbitrary external code. No Music jobs or
credentials are modified. See docs/qa/quality-gates.md and the Notion native
Android Quality Gates section for local workflow and operational documentation.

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
