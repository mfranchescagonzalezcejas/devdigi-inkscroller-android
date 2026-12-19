import os
from pathlib import Path
import pwd
import stat
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from runtime_identity import expected_runtime_argv, verify_process_identity, verify_service


class RuntimeIdentityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.proc_root = Path(self.tmp.name)
        self.pid = os.getpid()
        self.proc = self.proc_root / str(self.pid)
        (self.proc / 'fd').mkdir(parents=True)
        (self.proc / 'fdinfo').mkdir()
        self.uid = os.getuid()
        self.argv = ['/usr/bin/python3', '-B', '-E', '-s',
                     '/srv/deploy/ci/jenkins/live_runtime.py', '--root',
                     str(self.proc_root / 'runtime-v2'), '--pin', 'a' * 64]
        self.runtime_root = self.proc_root / 'runtime-v2'
        self.runtime_root.mkdir()
        (self.proc / 'status').write_text(
            f'Name:\tpython3\nUid:\t{self.uid}\t{self.uid}\t{self.uid}\t{self.uid}\n')
        (self.proc / 'cmdline').write_bytes(b'\0'.join(os.fsencode(arg) for arg in self.argv) + b'\0')
        self.lock = self.runtime_root / 'runtime.lock'
        self.lock.touch()
        (self.proc / 'fd' / '7').symlink_to(self.lock)
        (self.proc / 'fdinfo' / '7').write_text(
            f'pos:\t0\nflags:\t0100002\nlock:\t1: FLOCK ADVISORY WRITE {self.pid} 00:01:123 0 EOF\n')
        self.exec_start = (
            '{ path=/usr/bin/bash ; argv[]=/usr/bin/bash '
            '/home/example/live-runtime-host.sh /srv/deploy '
            + 'a' * 64 + ' ' + str(self.runtime_root) +
            ' ; ignore_errors=no ; start_time=[] }')
        self.fragment_path = self.proc_root / 'dispatcher.service'
        self.fragment_path.touch()
        self.properties = {
            'User': pwd.getpwuid(self.uid).pw_name,
            'MainPID': str(self.pid),
            'InvocationID': 'b' * 32,
            'NRestarts': '0',
            'ActiveState': 'active',
            'SubState': 'running',
            'UnitFileState': 'enabled',
            'ControlPID': '0',
            'DropInPaths': '',
            'NeedDaemonReload': 'no',
            'FragmentPath': str(self.fragment_path),
            'WorkingDirectory': str(self.runtime_root),
            'ExecStart': self.exec_start,
            'Restart': 'on-failure',
            'ProtectHome': 'read-only',
            'ProtectSystem': 'strict',
            'PrivateTmp': 'yes',
            'NoNewPrivileges': 'yes',
            'UMask': '0077',
        }

    def verify(self):
        verify_process_identity(self.pid, self.uid, self.argv, self.lock,
                                proc_root=self.proc_root)

    @staticmethod
    def root_owned_unit_stat(_):
        return SimpleNamespace(st_mode=stat.S_IFREG | 0o644, st_uid=0, st_gid=0, st_nlink=1)

    def test_accepts_matching_status_owner_arguments_and_mainpid_lock(self):
        self.verify()

    def test_rejects_uid_status_mismatch(self):
        (self.proc / 'status').write_text(
            f'Name:\tpython3\nUid:\t{self.uid}\t{self.uid + 1}\t{self.uid}\t{self.uid}\n')
        with self.assertRaisesRegex(RuntimeError, 'RUNTIME_UID_STATUS'):
            self.verify()

    def test_rejects_proc_directory_owner_mismatch(self):
        actual_stat = os.stat

        def stat_with_wrong_owner(path, *args, **kwargs):
            result = actual_stat(path, *args, **kwargs)
            if Path(path) == self.proc:
                values = list(result)
                values[4] = self.uid + 1
                return os.stat_result(values)
            return result

        with patch('runtime_identity.os.stat', side_effect=stat_with_wrong_owner):
            with self.assertRaisesRegex(RuntimeError, 'RUNTIME_UID_OWNER'):
                self.verify()

    def test_rejects_wrong_command_arguments(self):
        with self.assertRaisesRegex(RuntimeError, 'RUNTIME_COMMAND'):
            verify_process_identity(self.pid, self.uid, self.argv + ['unexpected'],
                                    self.lock, proc_root=self.proc_root)

    def test_rejects_process_without_mainpid_lock(self):
        (self.proc / 'fdinfo' / '7').write_text(
            f'lock:\t1: FLOCK ADVISORY WRITE {self.pid + 1} 00:01:123 0 EOF\n')
        with self.assertRaisesRegex(RuntimeError, 'LOCK_NOT_OWNED_BY_MAIN_PID'):
            self.verify()

    def test_verifies_two_matching_read_only_service_snapshots(self):
        snapshots = lambda unit: self.properties
        identity = verify_service(snapshot=snapshots, delay=lambda _: None,
                                  proc_root=self.proc_root, unit_lstat=self.root_owned_unit_stat)
        self.assertEqual((identity.pid, identity.invocation_id, identity.restart_count, identity.uid),
                         (self.pid, 'b' * 32, 0, self.uid))

    def test_rejects_systemd_user_different_from_operator(self):
        properties = self.properties | {'User': 'root'}
        with self.assertRaisesRegex(RuntimeError, 'SERVICE_USER_MISMATCH'):
            verify_service(snapshot=lambda unit: properties, delay=lambda _: None,
                           proc_root=self.proc_root, unit_lstat=self.root_owned_unit_stat)

    def test_rejects_security_property_downgrade(self):
        properties = self.properties | {'NoNewPrivileges': 'no'}
        with self.assertRaisesRegex(RuntimeError, 'SERVICE_SECURITY_PROPERTY'):
            verify_service(snapshot=lambda unit: properties, delay=lambda _: None,
                           proc_root=self.proc_root, unit_lstat=self.root_owned_unit_stat)

    def test_rejects_changed_invocation_between_snapshots(self):
        changed = self.properties | {'InvocationID': 'c' * 32}
        snapshots = iter((self.properties, changed))
        with self.assertRaisesRegex(RuntimeError, 'SERVICE_IDENTITY_UNSTABLE'):
            verify_service(snapshot=lambda unit: next(snapshots), delay=lambda _: None,
                           proc_root=self.proc_root, unit_lstat=self.root_owned_unit_stat)

    def test_rejects_non_root_owned_unit_file(self):
        non_root = SimpleNamespace(st_mode=stat.S_IFREG | 0o644,
                                   st_uid=self.uid or 1234, st_gid=self.uid or 1234,
                                   st_nlink=1)
        with self.assertRaisesRegex(RuntimeError, 'SERVICE_UNIT_FILE_UNSAFE'):
            verify_service(snapshot=lambda unit: self.properties, delay=lambda _: None,
                           proc_root=self.proc_root, unit_lstat=lambda _: non_root)

    def test_rejects_changed_mainpid_between_snapshots(self):
        changed = self.properties | {'MainPID': str(self.pid + 1)}
        snapshots = iter((self.properties, changed))
        with self.assertRaisesRegex(RuntimeError, 'SERVICE_IDENTITY_UNSTABLE'):
            verify_service(snapshot=lambda unit: next(snapshots), delay=lambda _: None,
                           proc_root=self.proc_root, unit_lstat=self.root_owned_unit_stat)


class RuntimeCommandTest(unittest.TestCase):
    def test_derives_exact_python_argv_from_expected_service_launcher(self):
        exec_start = (
            '{ path=/usr/bin/bash ; argv[]=/usr/bin/bash '
            '/home/example/live-runtime-host.sh /srv/deploy '
            + 'a' * 64 + ' /srv/runtime-v2 ; ignore_errors=no ; start_time=[] }')
        self.assertEqual(expected_runtime_argv(exec_start), [
            '/usr/bin/python3', '-B', '-E', '-s',
            '/srv/deploy/ci/jenkins/live_runtime.py', '--root',
            '/srv/runtime-v2', '--pin', 'a' * 64,
        ])

    def test_rejects_unexpected_launcher_shape(self):
        with self.assertRaisesRegex(RuntimeError, 'RUNTIME_EXECSTART'):
            expected_runtime_argv('{ path=/bin/bash ; argv[]=/bin/bash other.sh ; ignore_errors=no }')


if __name__ == '__main__':
    unittest.main(verbosity=2)
