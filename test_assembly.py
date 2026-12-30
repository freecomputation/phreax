"""Check public names at their checkout, package and MATE entry points."""

from configparser import ConfigParser
import json
from pathlib import Path
import runpy
import stat
import sys
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'console_core'))

from wires import BLOCKS, WIRES

PROGRAMS = {'system-console', 'system-coordinator', 'desktop-terminal', 'desktop-hub'}
TOOLS = {'trinityctl', 'workstation-preview', 'image-builder', 'boot-lab', 'guest-launcher', 'master-controller'}


class AssemblyTests(unittest.TestCase):
    def setUp(self):
        self.verify = runpy.run_path(str(ROOT / 'master-controller'))['validate_workstation']
        self.lock = json.loads((ROOT / 'workstation.lock').read_text('utf-8'))

    def test_only_current_commands_are_packaged(self):
        self.assertEqual(self.verify(self.lock), len(self.lock['files']))
        installed = {item['source'] for item in self.lock['files'] if item['mode'] == '0755'}
        self.assertEqual(installed, PROGRAMS)
        for name in PROGRAMS | TOOLS:
            self.assertTrue((ROOT / name).is_file(), name)
            self.assertTrue((ROOT / name).stat().st_mode & stat.S_IXUSR, name)
            self.assertRegex(name, '^[a-z]+(-[a-z]+)*$')

    def test_each_menu_and_autostart_command_matches_its_install_path(self):
        entries = [item for item in self.lock['files'] if item['source'].endswith('.desktop')]
        self.assertEqual(len(entries), len(PROGRAMS) + 1)
        names = set()
        for item in entries:
            config = ConfigParser(interpolation=None)
            config.read(ROOT / item['source'], encoding='utf-8')
            entry = config['Desktop Entry']
            name = entry['Name']
            names.add(name)
            self.assertEqual(item['source'], 'desktop/' + name + '.desktop')
            command = '/usr/bin/' + ('desktop-hub' if name == 'desktop-session' else name)
            self.assertEqual(entry['TryExec'], command)
            session = name in ('system-coordinator', 'desktop-session')
            args = {'system-coordinator': ' session', 'desktop-session': ' --session'}
            self.assertEqual(entry['Exec'], command + args.get(name, ''))
            if name == 'desktop-session':
                self.assertEqual(entry['OnlyShowIn'], 'MATE;')
                self.assertTrue(entry.getboolean('NoDisplay'))
            self.assertEqual(item['path'].startswith('etc/xdg/autostart/'), session)
            self.assertEqual(entry.getboolean('Terminal'), name == 'system-console')
        self.assertEqual(names, PROGRAMS | {'desktop-session'})

    def test_every_simulation_block_has_one_documented_name(self):
        self.assertEqual(len(set(BLOCKS)), len(BLOCKS))
        guide = (ROOT / 'docs/integration.md').read_text('utf-8')
        for name in BLOCKS:
            self.assertRegex(name, '^[a-z]+(-[a-z]+)+$')
            self.assertEqual(guide.count('| `' + name + '` |'), 1, name)
        self.assertIn('security-guardian', WIRES)

    def test_manifest_rejects_drift(self):
        files = self.lock['files']
        for key, value in [('source', 'another-command'), ('path', 'usr/bin/another-command'),
                           ('mode', '0777'), ('sha256', '0' * 64)]:
            changed = [dict(files[0], **{key: value})] + files[1:]
            self.assertRaises(ValueError, self.verify, dict(self.lock, files=changed))
        for changed in (files[:-1], files + [files[0]]):
            self.assertRaises(ValueError, self.verify, dict(self.lock, files=changed))


if __name__ == '__main__':
    unittest.main()
