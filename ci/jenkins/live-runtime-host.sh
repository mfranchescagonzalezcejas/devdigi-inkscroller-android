#!/usr/bin/bash
# Start only from a reviewed immutable deployment with an owner-pinned manifest.
set -euo pipefail
set +x
umask 077
[[ $# == 3 && $1 == /* && $2 =~ ^[a-f0-9]{64}$ && $3 == /* ]]
DEPLOY=$1; PIN=$2; ROOT=$3
[[ $(realpath -e -- "$DEPLOY") == "$DEPLOY" && $(realpath -e -- "$ROOT") == "$ROOT" ]]
[[ $(sha256sum "$DEPLOY/SHA256SUMS" | cut -d ' ' -f1) == "$PIN" ]]
(cd "$DEPLOY"; sha256sum --check --strict SHA256SUMS >/dev/null)
exec /usr/bin/python3 -B -E -s "$DEPLOY/ci/jenkins/live_runtime.py" --root "$ROOT" --pin "$PIN"
