"""Read-only verification of the trusted dispatcher systemd process."""
from dataclasses import dataclass
import os
from pathlib import Path
import pwd
import re
import shlex
import stat
import subprocess
import time


UNIT = 'devdigi-inkscroller-dispatcher-v2.service'
SYSTEMD_PROPERTIES = (
    'User', 'MainPID', 'InvocationID', 'NRestarts', 'ActiveState', 'SubState',
    'UnitFileState', 'ControlPID', 'DropInPaths', 'NeedDaemonReload',
    'FragmentPath', 'WorkingDirectory', 'ExecStart', 'Restart', 'ProtectHome', 'ProtectSystem',
    'PrivateTmp', 'NoNewPrivileges', 'UMask',
)


@dataclass(frozen=True)
class ServiceIdentity:
    pid: int
    invocation_id: str
    restart_count: int
    uid: int


def _require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def expected_runtime_argv(exec_start):
    """Translate the pinned launcher shape into the Python process argv."""
    path_match = re.search(r'\{\s*path=([^;]+);', exec_start)
    argv_matches = re.findall(r'argv\[\]=(.*?);\s*ignore_errors=', exec_start)
    _require(path_match is not None and len(argv_matches) == 1, 'RUNTIME_EXECSTART')
    launcher = path_match.group(1).strip()
    try:
        args = shlex.split(argv_matches[0])
    except ValueError as exc:
        raise RuntimeError('RUNTIME_EXECSTART') from exc
    _require(launcher == '/usr/bin/bash' and len(args) == 5 and
             args[0] == launcher and Path(args[1]).name == 'live-runtime-host.sh' and
             Path(args[2]).is_absolute() and re.fullmatch(r'[a-f0-9]{64}', args[3]) and
             Path(args[4]).is_absolute(), 'RUNTIME_EXECSTART')
    deployment, pin, root = args[2:]
    return [
        '/usr/bin/python3', '-B', '-E', '-s',
        str(Path(deployment) / 'ci/jenkins/live_runtime.py'),
        '--root', root, '--pin', pin,
    ]


def verify_process_identity(pid, expected_uid, expected_argv, lock_path, *,
                            proc_root=Path('/proc')):
    """Check kernel UID data, exact argv, and the MainPID's exclusive lock."""
    _require(pid > 1 and expected_uid >= 0, 'RUNTIME_PID_OR_UID')
    proc = Path(proc_root) / str(pid)
    try:
        owner_uid = proc.stat().st_uid
        status = (proc / 'status').read_text(encoding='ascii')
        raw_argv = (proc / 'cmdline').read_bytes()
    except (OSError, UnicodeError) as exc:
        raise RuntimeError('RUNTIME_GONE_OR_UNREADABLE') from exc

    uid_lines = [line for line in status.splitlines() if line.startswith('Uid:')]
    if len(uid_lines) != 1:
        raise RuntimeError('RUNTIME_UID_STATUS')
    try:
        process_uids = [int(value) for value in uid_lines[0].split()[1:]]
    except ValueError as exc:
        raise RuntimeError('RUNTIME_UID_STATUS') from exc
    _require(len(process_uids) == 4 and all(uid == expected_uid for uid in process_uids),
             'RUNTIME_UID_STATUS')
    _require(owner_uid == expected_uid, 'RUNTIME_UID_OWNER')

    _require(raw_argv.endswith(b'\0'), 'RUNTIME_COMMAND')
    actual_argv = raw_argv[:-1].split(b'\0')
    _require(actual_argv == [os.fsencode(arg) for arg in expected_argv], 'RUNTIME_COMMAND')

    lock_path = str(lock_path)
    try:
        descriptors = sorted((proc / 'fd').iterdir(), key=lambda item: item.name)
        for descriptor in descriptors:
            try:
                if os.readlink(descriptor) != lock_path:
                    continue
                fdinfo = (proc / 'fdinfo' / descriptor.name).read_text(encoding='ascii')
            except (FileNotFoundError, PermissionError):
                continue
            for line in fdinfo.splitlines():
                fields = line.split()
                if fields[:1] == ['lock:'] and fields[2:6] == [
                    'FLOCK', 'ADVISORY', 'WRITE', str(pid),
                ]:
                    return
    except (OSError, UnicodeError) as exc:
        raise RuntimeError('LOCK_NOT_OWNED_BY_MAIN_PID') from exc
    raise RuntimeError('LOCK_NOT_OWNED_BY_MAIN_PID')


def read_systemd_snapshot(unit=UNIT):
    command = [
        '/usr/bin/systemctl', '--system', '--no-pager', '--no-ask-password',
        'show', '--all', '--property=' + ','.join(SYSTEMD_PROPERTIES), unit,
    ]
    try:
        result = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True, timeout=20, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError('SYSTEMD_READ_FAILED') from exc
    _require(result.returncode == 0, 'SYSTEMD_READ_FAILED')
    properties = {}
    for line in result.stdout.splitlines():
        key, separator, value = line.partition('=')
        if separator and key in SYSTEMD_PROPERTIES:
            _require(key not in properties, 'SYSTEMD_PROPERTY_DUPLICATE')
            properties[key] = value
    _require(set(properties) == set(SYSTEMD_PROPERTIES), 'SYSTEMD_PROPERTY_MISSING')
    return properties


def _validate_unit_file(fragment_path, unit_lstat):
    path = Path(fragment_path)
    _require(path.is_absolute(), 'SERVICE_UNIT_PATH_INVALID')
    try:
        info = unit_lstat(path)
    except OSError as exc:
        raise RuntimeError('SERVICE_UNIT_FILE_UNREADABLE') from exc
    _require(stat.S_ISREG(info.st_mode) and info.st_uid == 0 and info.st_gid == 0 and
             info.st_nlink == 1 and stat.S_IMODE(info.st_mode) == 0o644,
             'SERVICE_UNIT_FILE_UNSAFE')


def _validate_snapshot(properties, unit_lstat=os.lstat):
    _require(properties['ActiveState'] == 'active' and properties['SubState'] == 'running' and
             properties['UnitFileState'] == 'enabled', 'SERVICE_NOT_ENABLED_RUNNING')
    _require(properties['ControlPID'] in ('', '0') and properties['DropInPaths'] == '' and
             properties['NeedDaemonReload'] == 'no', 'SERVICE_CONFIGURATION_UNEXPECTED')
    _require(properties['Restart'] == 'on-failure' and properties['ProtectHome'] == 'read-only' and
             properties['ProtectSystem'] == 'strict' and properties['PrivateTmp'] == 'yes' and
             properties['NoNewPrivileges'] == 'yes' and properties['UMask'] == '0077',
             'SERVICE_SECURITY_PROPERTY')
    _validate_unit_file(properties['FragmentPath'], unit_lstat)
    try:
        expected_user = pwd.getpwuid(os.getuid()).pw_name
        _require(properties['User'] == expected_user, 'SERVICE_USER_MISMATCH')
        uid = os.getuid()
        pid = int(properties['MainPID'])
        restarts = int(properties['NRestarts'])
    except (KeyError, ValueError, OSError) as exc:
        raise RuntimeError('SERVICE_IDENTITY_INVALID') from exc
    invocation = properties['InvocationID']
    _require(pid > 1 and re.fullmatch(r'[a-f0-9]{32}', invocation) and
             invocation != '0' * 32 and restarts >= 0, 'SERVICE_IDENTITY_INVALID')
    root = Path(properties['WorkingDirectory'])
    _require(root.is_absolute(), 'SERVICE_WORKDIR_INVALID')
    expected_argv = expected_runtime_argv(properties['ExecStart'])
    _require(expected_argv[-3] == str(root), 'SERVICE_WORKDIR_INVALID')
    return ServiceIdentity(pid, invocation, restarts, uid), root, expected_argv


def verify_service(unit=UNIT, *, interval=1.0, proc_root=Path('/proc'),
                   snapshot=read_systemd_snapshot, delay=time.sleep, unit_lstat=os.lstat):
    """Require two matching read-only systemd observations and process checks."""
    _require(0 <= interval <= 10, 'INVALID_INTERVAL')
    first = snapshot(unit)
    first_identity, first_root, first_argv = _validate_snapshot(first, unit_lstat)
    verify_process_identity(first_identity.pid, first_identity.uid, first_argv,
                            first_root / 'runtime.lock', proc_root=proc_root)
    delay(interval)
    second = snapshot(unit)
    second_identity, second_root, second_argv = _validate_snapshot(second, unit_lstat)
    _require((first_identity, first_root, first_argv, first['User']) ==
             (second_identity, second_root, second_argv, second['User']),
             'SERVICE_IDENTITY_UNSTABLE')
    verify_process_identity(second_identity.pid, second_identity.uid, second_argv,
                            second_root / 'runtime.lock', proc_root=proc_root)
    return second_identity


def main():
    identity = verify_service()
    print('SERVICE_IDENTITY=PASS')
    print('PROCESS_UID_STATUS=PASS')
    print('PROC_DIRECTORY_OWNER=PASS')
    print('EXECUTABLE_ARGUMENTS=PASS')
    print('MAINPID_LOCK=PASS')
    print('PID_INVOCATION_STABLE=PASS')
    print(f'RESTART_COUNT={identity.restart_count}')


if __name__ == '__main__':
    try:
        main()
    except RuntimeError as exc:
        reason = str(exc) if re.fullmatch(r'[A-Z_0-9]+', str(exc)) else 'IDENTITY_CHECK_FAILED'
        print(f'SERVICE_IDENTITY=FAIL:{reason}')
        raise SystemExit(1)
