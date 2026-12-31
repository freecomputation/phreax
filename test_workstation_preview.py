"""workstation-preview hardware, privacy and terminal presentation tests. All data synthetic."""
import io
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from workstation_preview import cli, probe, terminal

RELEASE = 'ID=trisquel\nVERSION_ID="12.0"\nVERSION_CODENAME="ecne"\n'
ROOT = Path(__file__).resolve().parent


class Observations(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)

    def put(self, name, data):
        item = self.path / name
        item.parent.mkdir(exist_ok=True, parents=True)
        item.write_text(data)
        return item

    def test_only_installed_ecne_amd64(self):
        self.assertTrue(probe.ecne(RELEASE))
        for source in (None, '', RELEASE + 'ID=trisquel', RELEASE.replace('12.0', '11.0'),
                       RELEASE.replace('ecne', 'other'), 'ID=$(touch bad)\n'):
            self.assertFalse(probe.ecne(source))
        for machine, arch, args in (('arm64', 'amd64', 'quiet'), ('x86_64', 'i386', 'quiet'),
                                    ('x86_64', 'amd64', 'boot=casper quiet'),
                                    ('x86_64', 'amd64', None)):
            obs = list(probe.platform_rows(RELEASE, machine, arch, args))
            self.assertTrue(any(r.blocks('toolkit') for r in obs))
        self.assertFalse(any(r.blocks('toolkit') for r in
                             probe.platform_rows(RELEASE, 'x86_64', 'amd64', 'quiet')))

    def test_power_ac_battery_missing_and_peripheral(self):
        self.assertEqual(probe.power(self.path).level, 'WARN')
        self.put('mouse/type', 'Battery')
        self.put('mouse/scope', 'Device')
        self.put('mouse/capacity', '2')
        self.put('system/type', 'Battery')
        self.put('system/status', 'Discharging')
        self.assertEqual(probe.power(self.path).level, 'HOLD')
        self.put('system/capacity', '19')
        self.assertTrue(probe.power(self.path).blocks('desktop'))
        self.put('system/capacity', '90')
        self.assertEqual(probe.power(self.path).level, 'WARN')
        self.put('adapter/type', 'Mains')
        self.put('adapter/online', '1')
        self.assertEqual(probe.power(self.path).level, 'OK')

    def test_thermal_uses_each_sensor_own_limit(self):
        self.assertEqual(probe.thermal(self.path).level, 'WARN')
        self.put('thermal_zone0/temp', '60000')
        self.put('thermal_zone0/trip_point_2_type', 'passive')
        self.put('thermal_zone0/trip_point_2_temp', '85000')
        self.put('thermal_zone3/temp', '84000')
        self.put('thermal_zone3/trip_point_0_type', 'critical')
        limit = self.put('thermal_zone3/trip_point_0_temp', '110000')
        self.assertEqual(probe.thermal(self.path).level, 'OK')
        limit.write_text('86000')
        self.assertEqual(probe.thermal(self.path).level, 'WARN')
        limit.write_text('83000')
        self.assertEqual(probe.thermal(self.path).level, 'HOLD')

    def test_luks_requires_all_underlying_devices(self):
        self.assertFalse(probe.luks_path(self.path))
        self.put('slaves/a/dm/uuid', 'CRYPT-LUKS2-fixture')
        self.assertTrue(probe.luks_path(self.path))
        self.put('slaves/b/dm/uuid', 'not-encrypted')
        self.assertFalse(probe.luks_path(self.path))
        self.put('slaves/b/dm/uuid', 'CRYPT-LUKS1-other')
        self.assertTrue(probe.luks_path(self.path))

    def test_required_and_optional_packages(self):
        record = 'Package: {}\nArchitecture: {}\nStatus: {}\n\n'
        data = record.format('git', 'amd64', 'hold ok installed')
        data += record.format('gdb', 'i386', 'install ok installed')
        data += record.format('guix', 'amd64', 'deinstall ok config-files')
        data += record.format('private-package', 'amd64', 'install ok installed')
        packages = probe.status_packages(self.put('status', data), {'git', 'gdb', 'guix'})
        self.assertEqual(packages, {'git'})
        rows = list(probe.package_rows(packages, False, ''))
        self.assertTrue(any(r.blocks('desktop') for r in rows))
        self.assertFalse(any(r.blocks('toolkit') for r in rows))
        for busy, audit in ((True, ''), (False, 'private failure'), (False, None)):
            rows = list(probe.package_rows(packages, busy, audit))
            self.assertTrue(any(r.blocks('toolkit') for r in rows))
            self.assertNotIn('private', str(rows))

    def test_insufficient_space_is_a_hold(self):
        with mock.patch.object(os, 'statvfs') as info:
            info.return_value = mock.Mock(f_flag=0, f_bavail=1, f_frsize=4096, f_files=0)
            self.assertTrue(probe.storage(self.path).blocks('desktop'))


class Presentation(unittest.TestCase):
    def test_cli_preview_is_explicit_and_plain(self):
        result = subprocess.run([ROOT / 'trinityctl', 'preview', '--plain'], text=True,
                                capture_output=True, check=True)
        self.assertIn('REHEARSAL', result.stdout)
        self.assertIn('MATE themes and wallpaper are unchanged', result.stdout)
        self.assertNotIn('\033', result.stdout)
        self.assertNotIn('now using', result.stdout)
        self.assertEqual(result.stderr, '')

    def test_no_escape_sequences_in_pipes(self):
        output = io.StringIO()
        ui = terminal.Console(stream=output)
        cli.preview(ui)
        ui.row(probe.Finding('HOLD', 'Test', 'Keep this warning visible'))
        self.assertNotIn('\033', output.getvalue())
        self.assertIn('HOLD', output.getvalue())
        self.assertTrue(output.getvalue().isascii())

    def test_static_preview_always_lists_six_steps(self):
        output = io.StringIO()
        ui = terminal.Console(plain=True, stream=output)
        cli.preview(ui)
        for i in range(1, 7):
            self.assertEqual(output.getvalue().count('%02d/06' % i), 1)
        self.assertIn('No checks ran', output.getvalue())
        self.assertNotIn('\x1b', output.getvalue())


if __name__ == '__main__':
    unittest.main()
