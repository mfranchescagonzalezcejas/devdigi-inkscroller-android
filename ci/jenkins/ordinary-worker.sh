#!/usr/bin/bash
# Offline pilot; invoked only from a separately trusted deployment for an owner-reviewed MR.
set -Eeuo pipefail
umask 077
[[ "$MODE" == offline ]]
[[ "$(readlink /proc/self/ns/pid)" != "$HOST_PID" ]]
if [[ "$MODE" == offline ]]; then
    [[ "$(readlink /proc/self/ns/net)" != "$HOST_NET" ]]
    python3 - <<'PY'
from pathlib import Path
assert {l.split(':')[0].strip() for l in Path('/proc/net/dev').read_text().splitlines()[2:]} <= {'lo'}
PY
fi
for p in /home /root /run/docker.sock /var/run/docker.sock /sys/fs/cgroup; do [[ ! -e "$p" ]]; done
python3 - <<'PY'
import os
from pathlib import Path
mounts=[l.split() for l in Path('/proc/self/mountinfo').read_text().splitlines()]
for target in ['/sdk','/jdk','/gradle','/usr','/input']+(['/dependencies'] if os.environ['MODE']=='offline' else []):
    rows=[r for r in mounts if r[4]==target or r[4].startswith(target+'/')]
    assert rows and all('ro' in r[5].split(',') for r in rows), target
assert not any(k.startswith('INKSCROLLER_') or 'TOKEN' in k or 'PASSWORD' in k or k=='SSH_AUTH_SOCK' for k in os.environ)
PY
mkdir -p "$HOME" "$GRADLE_USER_HOME" /work/evidence
git -c core.hooksPath=/dev/null clone --quiet --no-checkout /input/source.bundle /work/project
cd /work/project
git -c core.hooksPath=/dev/null checkout --quiet --detach "$SOURCE"
[[ "$(git rev-parse HEAD)" == "$SOURCE" && "$(git rev-parse 'HEAD^{tree}')" == "$TREE" ]]
[[ -z "$(git status --porcelain)" ]]
if [[ "$MODE" == offline ]]; then
    [[ "$(git merge-base "$SOURCE" "$TARGET")" == "$TARGET" ]]
    git diff --check --no-ext-diff --no-textconv "$TARGET" "$SOURCE"
    mkdir /work/snapshot
    git archive HEAD | tar -xf - -C /work/snapshot
    gitleaks dir --redact --no-banner /work/snapshot 2>&1 | tee /work/evidence/gitleaks.txt
    python3 -B tools/test_hook_policy.py 2>&1 | tee /work/evidence/hook-tests.txt
    python3 -B tools/test_quality_report.py 2>&1 | tee /work/evidence/validator-tests.txt
    python3 -B ci/jenkins/test_mr_contract.py 2>&1 | tee -a /work/evidence/validator-tests.txt
    python3 -B ci/jenkins/test_ordinary_runner.py 2>&1 | tee -a /work/evidence/validator-tests.txt
    python3 -B ci/jenkins/test_status_contract.py 2>&1 | tee -a /work/evidence/validator-tests.txt
    python3 -B ci/jenkins/test_status_coordinator.py 2>&1 | tee -a /work/evidence/validator-tests.txt
    python3 -B ci/jenkins/test_controller_authority.py 2>&1 | tee -a /work/evidence/validator-tests.txt
    python3 -B ci/jenkins/test_evidence_intake.py 2>&1 | tee -a /work/evidence/validator-tests.txt
    python3 -B ci/jenkins/test_evidence_transport.py 2>&1 | tee -a /work/evidence/validator-tests.txt
    python3 -B ci/jenkins/test_attempt_orchestration.py 2>&1 | tee -a /work/evidence/validator-tests.txt
    python3 -B ci/jenkins/test_agent_bridge.py 2>&1 | tee -a /work/evidence/validator-tests.txt
    python3 -B ci/jenkins/test_live_runtime.py 2>&1 | tee -a /work/evidence/validator-tests.txt
fi
ARGS=(--no-daemon --no-build-cache --no-configuration-cache --no-scan --console=plain --max-workers=2 -Porg.gradle.java.installations.auto-download=false -Porg.gradle.java.installations.auto-detect=false -Porg.gradle.java.installations.paths=/jdk)
if [[ "$MODE" == offline ]]; then ARGS+=(--offline); fi
# Use the host-selected Gradle distribution, not a candidate-controlled wrapper.
/gradle/bin/gradle "${ARGS[@]}" \
    :app:checkDevDebugAarMetadata :app:testDevDebugUnitTest \
    :app:lintDevDebug :app:assembleDevDebug :app:assembleDevDebugAndroidTest \
    </dev/null 2>&1 | tee /work/evidence/gradle.txt
python3 -B tools/quality_report.py app/build/test-results/testDevDebugUnitTest --minimum 28 | tee /work/evidence/jvm-summary.txt
[[ "$(git rev-parse HEAD)" == "$SOURCE" && "$(git rev-parse 'HEAD^{tree}')" == "$TREE" ]]
[[ -z "$(git status --porcelain)" ]]
if [[ "$MODE" == offline ]]; then
    mkdir /work/evidence/junit /work/evidence/apk /work/evidence/lint
    cp app/build/test-results/testDevDebugUnitTest/TEST-*.xml /work/evidence/junit/
    install -m 600 app/build/outputs/apk/dev/debug/app-dev-debug.apk /work/evidence/apk/
    install -m 600 app/build/outputs/apk/androidTest/dev/debug/app-dev-debug-androidTest.apk /work/evidence/apk/
    for f in app/build/reports/lint-results-devDebug.{xml,html}; do [[ -s "$f" ]] && install -m 600 "$f" /work/evidence/lint/; done
    test -s /work/evidence/lint/lint-results-devDebug.xml
    echo 'OFFLINE_MR_BUILD=PASS'
fi
