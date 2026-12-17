#!/usr/bin/bash
set -Eeuo pipefail
CGROUP=$(awk -F: '$1=="0"{print $3}' /proc/self/cgroup)
python3 - "/sys/fs/cgroup$CGROUP" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1])
for k,v in {'memory.high':5*1024**3,'memory.max':6*1024**3,'memory.swap.max':0,'pids.max':512}.items(): assert (p/k).read_text().strip()==str(v), k
q,period=map(int,(p/'cpu.max').read_text().split()); assert period and q==3*period
PY
ARGS=(--unshare-all --unshare-user --disable-userns --new-session --die-with-parent --clearenv
    --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib /lib64 --symlink usr/bin /sbin
    --proc /proc --dev /dev --dir /etc
    --ro-bind "$SDK" /sdk --ro-bind "$JDK" /jdk --ro-bind "$GRADLE" /gradle
    --ro-bind "$INPUT" /input --bind "$WORK" /work --size 536870912 --tmpfs /tmp
    --setenv HOME /work/home --setenv GRADLE_USER_HOME /work/gradle-home
    --setenv JAVA_HOME /jdk --setenv ANDROID_HOME /sdk --setenv ANDROID_SDK_ROOT /sdk
    --setenv PATH /usr/bin:/gradle/bin --setenv LC_ALL C.UTF-8
    --setenv JAVA_TOOL_OPTIONS '-Duser.home=/work/home' --setenv GIT_CONFIG_GLOBAL /dev/null --setenv GIT_CONFIG_NOSYSTEM 1
    --setenv HOST_NET "$(readlink /proc/self/ns/net)" --setenv HOST_PID "$(readlink /proc/self/ns/pid)"
    --setenv SOURCE "$SOURCE" --setenv TREE "$TREE" --setenv MODE "$MODE" --chdir /work)
for p in /etc/java-25-openjdk /etc/java25-openjdk /etc/ssl/certs /etc/ca-certificates; do
    if [[ -d "$p" ]]; then ARGS+=(--ro-bind "$p" "$p"); fi
done
if [[ "$MODE" == seed ]]; then
    # Only for the already-reviewed integrated baseline; network is deliberately enabled here.
    ARGS+=(--share-net --ro-bind "$(readlink -f /etc/resolv.conf)" /etc/resolv.conf)
    if [[ -f /etc/nsswitch.conf ]]; then ARGS+=(--ro-bind /etc/nsswitch.conf /etc/nsswitch.conf); fi
    ARGS+=(--ro-bind "$INPUT/hosts" /etc/hosts)
else
    ARGS+=(--ro-bind "$CACHE" /dependencies --setenv GRADLE_RO_DEP_CACHE /dependencies)
fi
exec /usr/bin/bwrap "${ARGS[@]}" /usr/bin/bash --noprofile --norc /input/quality-worker.sh
