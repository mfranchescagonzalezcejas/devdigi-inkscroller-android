/* Controller-owned INLINE definition, never loaded from candidate SCM.
 * Manual owner-only diagnostic. No trigger, GitLab status writer, or release.
 */
pipeline {
    agent { label 'victus-android' }
    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timeout(time: 30, unit: 'MINUTES')
    }
    parameters {
        string(name: 'MR_IID', defaultValue: '', description: 'Owner-reviewed same-project MR')
        string(name: 'APPROVED_SOURCE', defaultValue: '', description: 'Exact reviewed source SHA')
        string(name: 'APPROVED_TARGET', defaultValue: '', description: 'Exact reviewed develop SHA')
        string(name: 'APPROVED_TREE', defaultValue: '', description: 'Exact reviewed source tree')
    }
    stages {
        stage('Authorized diagnostic only') {
            steps {
                script {
                    if (env.NODE_NAME != 'victus-android' || env.JOB_NAME != 'DevDigi-InkScroller-CI/Pilot') {
                        error('Unexpected controller-selected job or agent')
                    }
                    if (env.INK_CI_ENABLED != 'YES' || !env.INK_CI_TRUSTED_ROOT?.trim() ||
                        !env.INK_CI_CONFIG?.trim() || !env.INK_CI_REQUEST_ROOT?.trim() || !env.INK_CI_OWNER_ID?.trim() ||
                        !env.INK_CI_TRUSTED_MANIFEST_SHA256?.trim() || !env.INK_CI_CONFIG_SHA256?.trim()) {
                        error('Pilot disabled or trusted configuration missing')
                    }
                    sh(label: 'Run reviewed candidate without status authority', script: '''#!/usr/bin/bash
set -euo pipefail
set +x
umask 077
# The ability to build this job must be restricted to the owner by Jenkins ACL.
# Parameters are authorized inputs ONLY after that operational ACL is verified.
[[ "$MR_IID" =~ ^[1-9][0-9]{0,8}$ && "$INK_CI_OWNER_ID" =~ ^[1-9][0-9]{0,11}$ ]]
for oid in "$APPROVED_SOURCE" "$APPROVED_TARGET" "$APPROVED_TREE"; do
    [[ "$oid" =~ ^[0-9a-f]{40}$ ]]
done
[[ "$INK_CI_TRUSTED_ROOT" == /* && "$INK_CI_CONFIG" == /* && "$INK_CI_REQUEST_ROOT" == /* ]]
# Pins are controller-owned, not supplied by a candidate or build parameter.
for oid in "$INK_CI_TRUSTED_MANIFEST_SHA256" "$INK_CI_CONFIG_SHA256"; do
    [[ "$oid" =~ ^[0-9a-f]{64}$ ]]
done
[[ "$(/usr/bin/sha256sum "$INK_CI_TRUSTED_ROOT/SHA256SUMS" | /usr/bin/cut -d ' ' -f 1)" == "$INK_CI_TRUSTED_MANIFEST_SHA256" ]]
[[ "$(/usr/bin/sha256sum "$INK_CI_CONFIG" | /usr/bin/cut -d ' ' -f 1)" == "$INK_CI_CONFIG_SHA256" ]]
(cd "$INK_CI_TRUSTED_ROOT"; /usr/bin/sha256sum --check --strict SHA256SUMS >/dev/null)
RUN=$(mktemp -d "$INK_CI_REQUEST_ROOT/request.XXXXXX")
python3 -B -E -s - "$RUN/approval.json" <<'PY'
import json, os, sys
from pathlib import Path
p = Path(sys.argv[1])
p.write_text(json.dumps(dict(project=90401187, owner=int(os.environ['INK_CI_OWNER_ID']), iid=int(os.environ['MR_IID']),
    source=os.environ['APPROVED_SOURCE'], target=os.environ['APPROVED_TARGET'], tree=os.environ['APPROVED_TREE'])))
PY
API=https://gitlab.com/api/v4/projects/90401187
fetch() {
    /usr/bin/curl -q --fail --silent --show-error --max-time 30 --max-filesize 1048576 \\
        --proto '=https' "$1" --output "$2"
}
fetch "$API/merge_requests/$MR_IID" "$RUN/mr-before.json"
/usr/bin/python3 -B -E -s "$INK_CI_TRUSTED_ROOT/ordinary_runner.py" \\
    --approval "$RUN/approval.json" --metadata "$RUN/mr-before.json" --config "$INK_CI_CONFIG"
fetch "$API/merge_requests/$MR_IID" "$RUN/mr-after.json"
fetch "$API/repository/branches/develop" "$RUN/target-after.json"
/usr/bin/python3 -B -E -s "$INK_CI_TRUSTED_ROOT/mr_contract.py" validate \\
    --approval "$RUN/approval.json" --metadata "$RUN/mr-after.json"
/usr/bin/python3 -B -E -s - "$RUN/target-after.json" "$APPROVED_TARGET" <<'PY'
import json, sys
from pathlib import Path
assert json.loads(Path(sys.argv[1]).read_text())['commit']['id'] == sys.argv[2], 'target changed'
PY
echo 'PILOT_DIAGNOSTIC=PASS; NO_REMOTE_STATUS_OR_MERGE_AUTHORITY'
''')
                }
            }
        }
    }
}
