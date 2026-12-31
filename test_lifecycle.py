"""Exercise the manager protocol without contacting a real user manager."""

import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent / 'backend'))
import lifecycle
from lifecycle import Service, UNIT, decode_state, public_state


class Manager:
    """A user manager confined to a test configuration tree."""

    def __init__(self, root):
        self.unit = root / UNIT
        self.unit.write_text('test', 'ascii')
        self.service = Service(root, self.run)
        self.active = False
        self.dropin = ''
        self.changes = []
        self.fail = None

    def run(self, action, *args):
        link, wants = self.service.links
        if action == 'show':
            loaded = link.is_symlink()
            fields = ['Id=' + UNIT, 'LoadState=' + ('loaded' if loaded else 'not-found'),
                      'FragmentPath=' + (str(self.unit) if loaded else ''),
                      'DropInPaths=' + self.dropin,
                      'UnitFileState=' + ('enabled' if wants.is_symlink() else 'linked'),
                      'ActiveState=' + ('active' if self.active else 'inactive'),
                      'SubState=' + ('running' if self.active else 'dead'),
                      'MainPID=' + ('486' if self.active else '0'),
                      'InvocationID=private']
            return SimpleNamespace(returncode=0 if loaded else 4, stdout='\n'.join(fields))
        self.changes.append(action)
        if action == self.fail:
            return SimpleNamespace(returncode=1)
        if action == 'enable':
            assert args == (str(self.unit),)
            for path in (link, wants):
                path.parent.mkdir(parents=True, exist_ok=True)
                if not path.is_symlink():
                    path.symlink_to(self.unit)
        elif action in ('start', 'restart', 'stop'):
            assert args == (UNIT,)
            self.active = action != 'stop'
        else:
            assert action == 'daemon-reload' and not args
        return SimpleNamespace(returncode=0)


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        env = patch.dict(os.environ, HOME=str(self.root), XDG_CONFIG_HOME=str(self.root / 'config'),
                         XDG_CONFIG_DIRS=str(self.root / 'xdg'))
        env.start()
        self.addCleanup(env.stop)
        for name in ('getuid', 'geteuid', 'getgid', 'getegid'):
            method = patch.object(lifecycle.os, name, return_value=1234)
            method.start()
            self.addCleanup(method.stop)
        self.manager = Manager(self.root)
        self.service = self.manager.service

    def test_start_stop_restart_and_remove(self):
        self.assertEqual(self.service.status()['state'], 'absent')
        self.assertRaises(ValueError, self.service.change, 'start')
        running = self.service.change('init')
        self.assertEqual(running, {'enabled': True, 'reload': False, 'state': 'running'})
        self.assertEqual(self.service.change('init'), running)
        self.assertEqual(self.manager.changes, ['enable', 'daemon-reload', 'start'])
        self.assertEqual(self.service.change('stop')['state'], 'stopped')
        self.service.change('stop')
        self.assertEqual(self.service.change('start'), running)
        self.assertEqual(self.service.change('restart'), running)
        extra = self.service.links[0].with_name('other.service')
        extra.write_text('other', 'ascii')
        self.assertEqual(self.service.change('remove')['state'], 'absent')
        self.service.change('remove')
        self.assertEqual(self.manager.changes[-5:], ['stop', 'start', 'restart', 'stop', 'daemon-reload'])
        self.assertFalse(any(path.is_symlink() for path in self.service.links))
        self.assertTrue(self.manager.unit.is_file() and extra.is_file())

    def test_keep_foreign_links_and_dropins(self):
        self.service.change('init')
        self.manager.dropin = '/test/override.conf'
        self.assertRaises(ValueError, self.service.change, 'remove')
        self.manager.dropin = ''
        link, wants = self.service.links
        wants.unlink()
        wants.symlink_to(self.root / 'another')
        self.assertRaises(ValueError, self.service.change, 'remove')
        self.assertTrue(link.is_symlink() and wants.is_symlink() and self.manager.active)
        wants.unlink()
        wants.write_text('preserve', 'ascii')
        self.assertRaises(ValueError, self.service.change, 'init')
        self.assertTrue(wants.is_file())

    def test_existing_login_and_root_rejected(self):
        entry = self.root / 'xdg/autostart/system-coordinator.desktop'
        entry.parent.mkdir(parents=True)
        entry.write_text('[Desktop Entry]\n', 'ascii')
        self.assertRaises(ValueError, self.service.change, 'init')
        override = self.root / 'config/autostart' / entry.name
        override.parent.mkdir(parents=True)
        override.write_text('[Desktop Entry]\nHidden=true\n', 'ascii')
        self.assertFalse(lifecycle.session_entry())
        with patch.object(lifecycle.os, 'geteuid', return_value=0):
            self.assertRaises(ValueError, self.service.change, 'init')
        self.assertFalse(self.manager.changes)

    def test_manager_failure_preserves_recovery_path(self):
        self.manager.fail = 'start'
        self.assertRaises(ValueError, self.service.change, 'init')
        self.assertFalse(self.service.matching_links())
        self.assertEqual(self.service.change('remove')['state'], 'absent')
        self.manager.fail = 'stop'
        self.service.change('init')
        self.assertRaises(ValueError, self.service.change, 'remove')
        self.assertEqual(len(self.service.matching_links()), 2)
        self.assertTrue(self.manager.active)

    def test_failed_reactivation_preserves_existing_links(self):
        self.service.change('init')
        self.service.change('stop')
        self.manager.fail = 'start'
        self.assertRaises(ValueError, self.service.change, 'init')
        self.assertEqual(len(self.service.matching_links()), 2)
        self.assertFalse(self.manager.active)

    def test_malformed_service_or_foreign_fragment(self):
        good = ('Id=' + UNIT + '\nLoadState=loaded\nActiveState=active\nSubState=running\n'
                'MainPID=20\nFragmentPath=/expected\nInvocationID=private')
        self.assertEqual(decode_state(good, '/other')['state'], 'foreign')
        for bad in ('', good + '\nMainPID=20', good.replace('20', 'one'),
                    good.replace('20', '0'), good.replace('running', 'exited')):
            self.assertEqual(decode_state(bad, '/expected')['state'], 'unknown')
        self.assertEqual(public_state(decode_state(good, '/expected')),
                         {'state': 'running', 'enabled': False, 'reload': False})


if __name__ == '__main__':
    unittest.main()
