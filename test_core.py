"""Test Trinity Core without a desktop, package transaction or user service."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / 'backend'), str(ROOT / 'console_core')]

import master_controller as control
from event_matrix import frame
from records import Journal, folder
from recovery import history, inspect_history, repair
from wires import GOOD

SERVICE = {'state': 'running', 'enabled': True, 'reload': False,
           'pid': 999, 'invocation': 'private'}
JOURNAL = {'state': 'valid', 'records': 2, 'quarantine': False}


class AssessmentTests(unittest.TestCase):
    def test_snapshot_does_not_depend_on_recorded_good_news(self):
        report = control.assessment(SERVICE, JOURNAL, GOOD)
        self.assertTrue(report['checks_passed'])
        self.assertNotIn('pid', report['service'])
        self.assertNotIn('invocation', report['service'])
        self.assertIsNone(report['security'])
        for key in GOOD:
            facts = GOOD.copy()
            del facts[key]
            report = control.assessment(SERVICE, JOURNAL, facts)
            self.assertFalse(report['checks_passed'])
            self.assertEqual(report['sample']['optional_work'], 'hold')

    def test_manager_and_record_evidence_are_separate(self):
        for changed in ({'enabled': False}, {'reload': True}, {'state': 'stopped'},
                        {'state': 'unknown'}, {'state': 'foreign'}):
            service = SERVICE.copy()
            service.update(changed)
            report = control.assessment(service, JOURNAL, GOOD)
            self.assertFalse(report['checks_passed'])
            self.assertEqual(report['sample']['optional_work'], 'allow')
        for journal in ({'state': 'blocked'}, {'state': 'empty'}, {'state': 'recoverable'},
                        {'state': 'valid', 'records': 0}):
            self.assertFalse(control.assessment(SERVICE, journal, GOOD)['checks_passed'])
        self.assertFalse(control.assessment(SERVICE, JOURNAL, GOOD, {'review': True})['checks_passed'])
        self.assertTrue(control.assessment(SERVICE, JOURNAL, GOOD, {'review': False})['checks_passed'])

    def test_command_ownership(self):
        self.assertFalse(set(control.COORDINATOR) & set(control.CONSOLE))
        self.assertEqual(set(control.COMMANDS), set(control.COORDINATOR) | set(control.CONSOLE) |
                         set(control.ACTIONS) | {'status', 'health', 'inspect', 'kernel',
                                                 'measure', 'history', 'repair', 'convert'})
        self.assertFalse({'session', 'install', 'upgrade', 'reboot', 'watch'} & set(control.COMMANDS))


class CoreTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        env = patch.dict(os.environ, XDG_STATE_HOME=str(self.home), HOME=str(self.home))
        env.start()
        self.addCleanup(env.stop)
        self.path = folder() / 'history.json'
        self.backup = folder() / 'history.previous.json'
        self.saved = folder() / 'history.damaged.json'

    def populate(self):
        with Journal(repair=True) as journal:
            for index, memory in enumerate(('available', 'low', 'available')):
                row = frame(dict(GOOD, memory=memory), 900, index * 5, 60)
                journal.remember(dict(row, remaining=0))

    def cli(self, *args, program='trinityctl', code=0):
        result = subprocess.run([sys.executable, '-I', '-B', ROOT / program, *args],
                                text=True, capture_output=True, timeout=15, cwd=self.home,
                                env={'HOME': str(self.home), 'XDG_STATE_HOME': str(self.home),
                                     'PATH': '/usr/bin:/bin', 'LC_ALL': 'C'})
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout

    def test_both_entry_points_default_to_trisquel_and_leave_no_state(self):
        for command in ('simulate', 'history', 'kernel', 'repair', 'event-matrix', 'convert'):
            report = self.cli(command, '--json')
            self.assertEqual(json.loads(report), json.loads(self.cli(command, '--json',
                                                                    program='master-controller')))
            if command == 'simulate':
                self.assertEqual(json.loads(report)['case'], 'backend')
            if command == 'repair':
                self.assertEqual(json.loads(report)['action'], 'none')
        self.assertFalse(list(self.home.iterdir()))

    def test_argument_checks_before_any_live_action(self):
        for args in [('kernel', '--expected', 'one'), ('status', '--expected', 'one', '--fallback', 'one'),
                     ('history', '--limit', '33'), ('repair', '--ap'), ('measure', '--seconds', '2'),
                     ('security-patcher', '--o'), ('security-patcher', '--open', '--json'),
                     ('init', '--system')]:
            self.cli(*args, code=2)
        self.assertFalse(list(self.home.iterdir()))

    def test_inspect_links_live_inputs_and_keeps_history_separate(self):
        self.populate()
        args = SimpleNamespace(command='inspect', expected=None, fallback=None, interval=30)
        manager = SimpleNamespace(status=lambda: SERVICE)
        with patch.object(control, 'sample', return_value=({}, dict(GOOD, power='battery'))):
            report, code = control.run(ROOT, manager, args)
            self.assertEqual(code, 0)
            self.assertEqual(len(report['wires']), 9)
            self.assertEqual(report['contributors'][0]['wire'], 'power')
            self.assertEqual(report['patterns']['low_memory_boots'], 1)
            self.assertNotIn('private', json.dumps(report))
            args.command = 'health'
            self.assertEqual(control.run(ROOT, manager, args)[1], 1)
        args.security = True
        with patch.object(control, 'sample', return_value=({}, GOOD)), patch(
                'security_patcher.scan', return_value={'status': 'package evidence unavailable',
                                                       'packages': []}):
            report, code = control.run(ROOT, manager, args)
            self.assertEqual(code, 1)
            self.assertTrue(report['security']['review'])

    def test_history_is_bounded_and_strips_raw_clocks(self):
        self.populate()
        report = history(2)
        self.assertEqual([row['event'] for row in report['events']], ['defer', 'resume'])
        self.assertEqual(report['journal']['records'], 3)
        for key in ('boot', 'at', 'expires'):
            self.assertNotIn(key, report['events'][0])
        for limit in (-1, 0, 33):
            self.assertRaises(ValueError, history, limit)

    def test_preview_never_writes_and_second_recovery_is_blocked(self):
        self.populate()
        previous = self.backup.read_bytes()
        self.path.write_bytes(b'invalid')
        report = repair()
        self.assertFalse(report['applied'])
        self.assertEqual(report['action'], 'restore-previous')
        self.assertFalse(self.saved.exists())
        self.assertEqual(self.path.read_bytes(), b'invalid')
        if os.geteuid() == 0:
            self.assertRaises(ValueError, repair, True)
            return
        result = repair(True)
        self.assertTrue(result['applied'])
        self.assertEqual(self.saved.read_bytes(), b'invalid')
        self.assertEqual(self.path.read_bytes(), previous)
        self.assertEqual(repair(True)['action'], 'none')
        self.path.write_bytes(b'invalid again')
        self.assertEqual(repair(True)['action'], 'hold')
        self.assertEqual(self.saved.read_bytes(), b'invalid')
        self.assertEqual(self.path.read_bytes(), b'invalid again')

    def test_busy_writer_and_damaged_or_linked_backup(self):
        self.populate()
        with Journal() as writer:
            writer.path.write_bytes(b'bad')
            if os.geteuid() != 0:
                self.assertEqual(repair(True)['action'], 'busy')
        self.backup.write_text('bad', 'ascii')
        self.assertEqual(repair()['action'], 'hold')
        self.backup.unlink()
        self.backup.symlink_to(self.path)
        self.assertEqual(repair()['action'], 'hold')
        self.backup.unlink()
        self.path.unlink()
        self.path.symlink_to(self.home / 'absent')
        self.assertEqual(inspect_history()[0]['state'], 'blocked')
        self.assertFalse(self.saved.exists())

    def test_unexpected_permissions_and_missing_primary(self):
        self.populate()
        self.path.chmod(0o644)
        self.assertEqual(history(1)['journal']['state'], 'blocked')
        self.path.unlink()
        self.assertEqual(repair()['action'], 'hold')
        folder().chmod(0o755)
        self.assertEqual(inspect_history()[0]['state'], 'blocked')


if __name__ == '__main__':
    unittest.main()
