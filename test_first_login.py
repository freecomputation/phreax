"""Offline fixtures for first login. No installed program or service is invoked."""
from contextlib import redirect_stdout
import io
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

app = runpy.run_path(str(Path(__file__).resolve().parent / 'trinityctl'))


class Units(unittest.TestCase):
    def report(self, name, changes=None):
        fields = dict(Id=name, LoadState='loaded', ActiveState='active', UnitFileState='enabled')
        if name == 'security-guardian.service':
            fields['StatusText'] = 'Monitoring | 0 high, 0 review, 0 unknown'
        if name in app['MAINTENANCE']:
            del fields['UnitFileState']
            fields.update(ActiveState='inactive', Result='success', ConditionResult='yes',
                          ExecMainCode='1', ExecMainStatus='0', ExecMainStartTimestampMonotonic='123',
                          ExecMainExitTimestampMonotonic='456')
        expected = set(fields)
        fields.update(changes or {})

        def query(argv):
            self.assertEqual(argv[:6], ['/usr/bin/systemctl', '--system', '--no-pager',
                                        '--no-ask-password', 'show', '--all'])
            self.assertEqual(len(argv), 8)
            self.assertEqual(argv[-1], name)
            self.assertTrue(argv[6].startswith('--property='))
            self.assertEqual(set(argv[6].split('=', 1)[1].split(',')), expected)
            return '\n'.join(k + '=' + v for k, v in fields.items() if v is not None)
        return app['login_unit'](name, query)

    def test_active_units_and_completed_jobs(self):
        self.assertEqual(set(app['GUARDIAN_UNITS']), {'security-guardian.service', 'security-guardian-home.service',
                                                  'security-guardian-packages.timer', 'security-guardian-privilege.timer'})
        self.assertEqual(set(app['MAINTENANCE']), {'security-guardian-packages.service', 'security-guardian-privilege.service'})
        for name in app['GUARDIAN_UNITS'] + app['MAINTENANCE']:
            self.assertEqual(self.report(name)[0], 'OK')

    def test_degraded_coordinator_and_missing_desktop_monitor(self):
        row = self.report('security-guardian.service', {'StatusText': 'Degraded | private-message\x1b'})
        self.assertEqual(row[0], 'CHECK')
        self.assertNotIn('private-message', row[1])
        self.assertNotIn('\x1b', row[1])
        self.assertEqual(self.report('security-guardian.service', {'StatusText': ''})[0], 'UNKNOWN')
        self.assertEqual(self.report('security-guardian-home.service', {'LoadState': 'not-found'})[0], 'UNKNOWN')
        self.assertEqual(self.report('security-guardian.service', {'LoadState': 'not-found'})[0], 'CHECK')

    def test_monitor_and_timer_state(self):
        for name in app['GUARDIAN_UNITS']:
            for key, value in [('ActiveState', 'inactive'), ('UnitFileState', 'disabled')]:
                self.assertEqual(self.report(name, {key: value})[0], 'CHECK')
                self.assertEqual(self.report(name, {key: None})[0], 'UNKNOWN')

    def test_active_timer_does_not_prove_a_completed_run(self):
        self.assertEqual(self.report('security-guardian-packages.timer')[0], 'OK')
        for fields in [{'ConditionResult': 'no'}, {'ConditionResult': None},
                       {'ActiveState': 'activating'}, {'ExecMainCode': None},
                       {'ExecMainStatus': ''}, {'Result': None},
                       {'ExecMainStartTimestampMonotonic': '0'},
                       {'ExecMainExitTimestampMonotonic': '122'},
                       {'ExecMainExitTimestampMonotonic': '0'},
                       {'ExecMainExitTimestampMonotonic': '18446744073709551615'},
                       {'ExecMainExitTimestampMonotonic': 'invalid'}]:
            self.assertEqual(self.report('security-guardian-packages.service', fields)[0], 'UNKNOWN')

    def test_maintenance_review_failure_and_signal(self):
        unit = 'security-guardian-privilege.service'
        fields = dict(ActiveState='failed', Result='exit-code', ExecMainStatus='3')
        flag, detail = self.report(unit, fields)
        self.assertEqual(flag, 'CHECK')
        self.assertIn('findings', detail)
        for change in [dict(ExecMainStatus='1'), dict(ExecMainCode='2'), dict(Result='timeout')]:
            flag, detail = self.report(unit, dict(fields, **change))
            self.assertEqual(flag, 'CHECK')
            self.assertNotIn('findings', detail)
        self.assertEqual(self.report(unit, {'ExecMainStatus': '1'})[0], 'CHECK')
        self.assertEqual(self.report(unit, {'Result': 'signal'})[0], 'CHECK')

    def test_incomplete_ambiguous_and_unavailable_output(self):
        name = 'security-guardian-packages.timer'
        raw = 'Id=' + name + '\nLoadState=loaded\nActiveState=active\nUnitFileState=enabled'
        for data in [None, '', 'private', raw + '\nActiveState=active', raw + '\nNote=private',
                     raw + 'x' * 4096, raw.replace(name, 'private.timer')]:
            flag, description = app['login_unit'](name, lambda args: data)
            self.assertEqual(flag, 'UNKNOWN')
            self.assertNotIn('private', description)


class Copies(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.original = Path(tmp.name) / 'private-reference'
        self.installed = Path(tmp.name) / 'installed'
        self.payload = b'a' * 65536 + b'b'
        self.installed.write_bytes(self.payload)

    def check(self, expected):
        flag, label = app['installer_copy'](self.original, self.installed)
        self.assertEqual(flag, expected)
        self.assertNotIn('private-reference', label)
        self.assertEqual(self.installed.read_bytes(), self.payload)

    def test_comparison_across_blocks_and_size_limits(self):
        self.check('UNKNOWN')
        self.original.write_bytes(self.payload)
        self.check('OK')
        self.original.write_bytes(self.payload[:-1] + b'c')
        self.check('CHECK')
        self.original.write_bytes(self.payload[:-1])
        self.check('CHECK')
        for size in (0, 32 * 1024 * 1024 + 1):
            for path in (self.original, self.installed):
                with path.open('wb') as out:
                    out.truncate(size)
            self.assertEqual(app['installer_copy'](self.original, self.installed)[0], 'CHECK')

    def test_copy_changed_during_inspection(self):
        self.original.write_bytes(self.payload)
        with mock.patch.object(os, 'fstat', return_value=self.installed.lstat()):
            self.check('CHECK')

    def test_same_inode_symlink_and_fifo(self):
        self.assertEqual(app['installer_copy'](self.installed, self.installed)[0], 'CHECK')
        os.link(self.installed, self.original)
        self.check('CHECK')
        self.original.unlink()
        self.original.symlink_to(self.installed)
        self.check('CHECK')
        self.original.unlink()
        os.mkfifo(self.original)
        self.check('CHECK')


class Session(unittest.TestCase):
    def test_desktop_probe_is_fixed_and_quiet(self):
        env = dict(DISPLAY=':42', DBUS_SESSION_BUS_ADDRESS='private', XDG_CURRENT_DESKTOP='X:MATE',
                   HOME='/test', SECRET='private', PATH='/test')
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(subprocess, 'run') as run:
            for code, expected in [(0, 'OK'), (1, 'CHECK'), (-9, 'UNKNOWN'), (2, 'UNKNOWN')]:
                run.return_value.returncode = code
                self.assertEqual(app['desktop_verification']()[0], expected)
                args, opts = run.call_args
                self.assertEqual(args, (['/usr/bin/workstation-installer', 'verify', '--plain'],))
                self.assertEqual(opts['env']['PATH'], '/usr/bin:/bin')
                self.assertNotIn('SECRET', opts['env'])
                for key in ('stdin', 'stdout', 'stderr'):
                    self.assertEqual(opts[key], subprocess.DEVNULL)
                self.assertGreater(opts['timeout'], 0)
            for error in [OSError('private'), subprocess.TimeoutExpired('private', 60)]:
                run.side_effect = error
                flag, detail = app['desktop_verification']()
                self.assertEqual(flag, 'UNKNOWN')
                self.assertNotIn('private', detail)

    def test_outside_mate(self):
        with mock.patch.dict(os.environ, {}, clear=True), mock.patch.object(subprocess, 'run') as run:
            self.assertEqual(app['desktop_verification']()[0], 'UNKNOWN')
            run.assert_not_called()

    def test_account_and_program_guards(self):
        rows = app['first_login_rows']
        probes = {k: mock.Mock(return_value=('OK', k)) for k in
                  ('installer_copy', 'desktop_verification', 'bundle_row', 'login_unit')}
        with mock.patch.dict(rows.__globals__, probes), mock.patch.object(os, 'getuid') as uid, \
                mock.patch.object(os, 'geteuid') as euid:
            for real, effective in [(0, 0), (1000, 0), (1000, 1001)]:
                uid.return_value, euid.return_value = real, effective
                self.assertEqual([r[0] for r in rows('private')], ['CHECK'])
            for probe in probes.values():
                probe.assert_not_called()
            uid.return_value = euid.return_value = 1000
            for flag in ['CHECK', 'UNKNOWN']:
                probes['installer_copy'].return_value = (flag, 'unavailable')
                self.assertEqual([r[0] for r in rows('private')], [flag, 'UNKNOWN'] + ['OK'] * 7)
                probes['desktop_verification'].assert_not_called()
            probes['installer_copy'].return_value = ('OK', 'matched')
            self.assertEqual([r[0] for r in rows('private')], ['OK'] * 9)
            probes['desktop_verification'].assert_called_once_with()
            probes['bundle_row'].assert_called_with(Path('/usr/local/lib/security-guardian/security-guardian'))

    def test_cli_exit_and_private_output(self):
        main = app['main']
        for flag, result in [('OK', 0), ('CHECK', 1), ('UNKNOWN', 1)]:
            output = io.StringIO()
            with mock.patch.dict(main.__globals__, first_login_rows=lambda path: [(flag, 'fixture')]), \
                    mock.patch.object(sys, 'argv', ['trinityctl', 'first-login', '/private-path']), \
                    redirect_stdout(output):
                self.assertEqual(main(), result)
            self.assertIn('%-8s fixture' % flag, output.getvalue())
            self.assertIn('1 ' + flag, output.getvalue())
            self.assertNotIn('/private-path', output.getvalue())
            self.assertNotIn('Seccomp', output.getvalue())


if __name__ == '__main__':
    unittest.main()
