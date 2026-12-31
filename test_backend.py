"""Check the portable backend using a disposable tree and no live desktop."""

from configparser import ConfigParser
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest

import build_backend as backend


class BackendTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.lock = json.loads((backend.ROOT / 'workstation.lock').read_text('utf-8'))

    def test_archive_has_only_runtime_files_and_license(self):
        path = backend.build(self.root / 'out')
        first = path.read_bytes()
        self.assertEqual(backend.build(self.root / 'out').read_bytes(), first)
        expected = {'trinity-backend/' + name: (mode, data)
                    for name, mode, data in backend.inputs(backend.ROOT)}
        expected_paths = {'trinity-backend/LICENSE', 'trinity-backend/bin/system-console',
                          'trinity-backend/bin/system-coordinator'}
        expected_paths.update('trinity-backend/lib/trinity/system-console/' + name
                              for name in backend.MODULES)
        expected_paths.update('trinity-backend/' + path for path, _ in backend.PORTABLE.values())
        self.assertEqual(set(expected), expected_paths)
        self.assertFalse(any(name.endswith('.desktop') or '/etc/' in name for name in expected))
        with tarfile.open(path, 'r:gz') as archive:
            for entry in archive:
                self.assertTrue(entry.isfile())
                mode, data = expected.pop(entry.name)
                self.assertEqual((entry.mode, entry.mtime, entry.uid, entry.gid), (mode, 0, 0, 0))
                self.assertEqual(archive.extractfile(entry).read(), data)
                # Materialize only the exact checked regular files under this test root.
                member = self.root / entry.name
                member.parent.mkdir(exist_ok=True, parents=True)
                member.write_bytes(data)
                member.chmod(mode)
        self.assertFalse(expected)
        home = self.root / 'home'
        home.mkdir()
        for name, args in [('system-coordinator', ['event-matrix', '--json']),
                           ('system-console', ['simulate', 'all', '--json']),
                           ('trinityctl', ['simulate', '--json']),
                           ('trinityctl', ['convert', 'plan', '--json']),
                           ('trinityctl', ['history', '--json']),
                           ('trinityctl', ['kernel', '--json']),
                           ('trinityctl', ['repair', '--json'])]:
            cmd = self.root / 'trinity-backend' / 'bin' / name
            run = subprocess.run([sys.executable, '-I', cmd] + args, cwd=home,
                                 env={'HOME': str(home), 'LC_ALL': 'C', 'PATH': '/usr/bin:/bin'},
                                 text=True, capture_output=True, timeout=15)
            self.assertEqual(run.returncode, 0, run.stderr)
            report = json.loads(run.stdout)
            if name == 'system-console':
                self.assertTrue(report['cases'])
                self.assertTrue(all(case['matches'] for case in report['cases']))
            elif name == 'system-coordinator':
                self.assertIn('origins', report)
            elif args[0] == 'simulate':
                self.assertEqual(report['case'], 'backend')
                self.assertEqual(report['state']['system'], 'Trisquel')
            elif args[0] == 'convert':
                self.assertEqual(report['study'], 'handoff-01')
                self.assertFalse(report['installed_services_changed'])
            elif args[0] == 'history':
                self.assertEqual(report['events'], [])
            elif args[0] == 'kernel':
                self.assertIsNone(report['candidate'])
            else:
                self.assertEqual(report['action'], 'none')
        self.assertFalse(list(home.iterdir()))

    def test_manifest_rejects_drift_and_extra_files(self):
        files = self.lock['files']
        for field, value in [('source', '../secret'), ('mode', '0777'), ('path', 'etc/os-release')]:
            changed = [dict(files[0], **{field: value})] + files[1:]
            self.assertRaises(ValueError, backend.plan, dict(self.lock, files=changed))
        for changed in (files[1:], files + [files[0]], files + [dict(files[0], source='desktop-hub')]):
            self.assertRaises(ValueError, backend.plan, dict(self.lock, files=changed))

    def test_user_unit_runs_only_the_adjacent_quiet_coordinator(self):
        unit = ConfigParser(interpolation=None, strict=True)
        unit.read_string((backend.ROOT / 'trinity-coordinator.service').read_text('utf-8'))
        self.assertEqual(unit['Install']['WantedBy'], 'default.target')
        service = unit['Service']
        self.assertEqual(service['ExecStart'], '/usr/bin/python3 -I -B "%Y/system-coordinator" session')
        self.assertEqual(service['Type'], 'exec')
        self.assertEqual(service['RestartPreventExitStatus'], '2')
        self.assertEqual(service['KillSignal'], 'SIGINT')
        self.assertEqual([key for key in service if key.startswith('exec')], ['execstart'])
        self.assertNotIn('User', service)
        self.assertEqual(backend.PORTABLE['trinity-coordinator.service'],
                         ('bin/trinity-coordinator.service', '0644'))

    def test_portable_manifest_is_closed(self):
        lock = json.loads((backend.ROOT / 'backend.lock').read_text('utf-8'))
        files = lock['files']
        self.assertEqual(len(backend.portable_plan(lock)), 8)
        for changed in (files[:-1], files + [files[0]], files + [dict(files[0], source='desktop-hub')]):
            self.assertRaises(ValueError, backend.portable_plan, dict(lock, files=changed))
        for field, value in [('source', '../secret'), ('mode', '0777'), ('path', 'etc/os-release')]:
            changed = [dict(files[0], **{field: value})] + files[1:]
            self.assertRaises(ValueError, backend.portable_plan, dict(lock, files=changed))

    def test_changed_input_preserves_previous_output(self):
        path = backend.build(self.root / 'out')
        before = hashlib.sha256(path.read_bytes()).digest()
        source = self.root / 'source'
        source.mkdir()
        (source / 'workstation.lock').write_text(json.dumps(self.lock), 'utf-8')
        first = backend.plan(self.lock)[0][0]
        item = source / first
        item.parent.mkdir(exist_ok=True, parents=True)
        item.write_bytes(b'changed')
        self.assertRaisesRegex(ValueError, 'differs', backend.build, path.parent, source)
        self.assertEqual(hashlib.sha256(path.read_bytes()).digest(), before)


if __name__ == '__main__':
    unittest.main()
