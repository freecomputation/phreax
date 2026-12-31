"""Offline tests for system-console. All changes are in a simulated workstation."""

import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'console_core'))

from layout import layout
from playback import Debugger
from rehearsal import CASES, WARNING, simulate
from wires import BLOCKS, GOOD, WIRES, injection
from fault_tester import exercise_faults, explain, explanation_lines


class RehearsalTests(unittest.TestCase):
    def test_every_expected_outcome(self):
        for case, (title, expected) in CASES.items():
            result = simulate(case)
            self.assertEqual(result['outcome'], expected)
            self.assertTrue(result['simulation'])
            self.assertEqual(result['state']['fallback'], 'Linux-libre')
            self.assertEqual(result['state']['files'], 'preserved')
            self.assertLessEqual(result['repairs'], 1)
            for i, row in enumerate(result['steps']):
                self.assertEqual(row['index'], i)
                self.assertEqual(row['state']['desktop'], 'MATE')
                self.assertNotIn('desktop', row['changed'])
                self.assertIn(row['block'], BLOCKS)
                if row['requires_ready'] and row['changed']:
                    self.assertEqual(row['choice']['optional_work'], 'allow')

    def test_backend_without_conversion_or_desktop_actions(self):
        for case in ('backend', 'suspend', 'history-repair', 'history-hold'):
            result = simulate(case)
            for row in result['steps']:
                self.assertNotIn(row['block'], ('grub-boot', 'desktop-session', 'workstation-installer'))
                self.assertEqual(row['state']['system'], 'Trisquel')
                self.assertEqual(row['state']['package'], 'absent')
                self.assertEqual(row['state']['running'], 'Linux-libre')
                self.assertFalse(set(row['changed']) - {'history'})
        self.assertEqual(simulate('history-repair')['repairs'], 1)
        self.assertEqual(simulate('history-repair')['state']['history'], 'restored')
        self.assertEqual(simulate('history-hold')['repairs'], 0)
        self.assertEqual(simulate('history-hold')['state']['history'], 'damaged')

    def test_wake_requires_new_readings(self):
        rows = simulate('suspend')['steps']
        self.assertEqual(rows[4]['choice']['reasons'], ['settling'])
        self.assertEqual(rows[5]['event'], 'resume')
        interrupted = simulate('suspend', injection('power', 4, 'stale'))
        self.assertEqual(interrupted['outcome'], 'held')
        self.assertEqual(interrupted['steps'][-1]['choice']['reasons'], ['power-unknown'])

    def test_recovery_and_cancellation(self):
        for case in ('bad-package', 'persistent'):
            self.assertEqual(simulate(case)['state']['system'], 'Trisquel')
        for case in ('cancel', 'no-backup', 'security-guardian'):
            self.assertEqual(simulate(case)['state']['package'], 'absent')
        self.assertEqual(simulate('desktop')['repairs'], 1)
        self.assertEqual(simulate('persistent')['repairs'], 1)
        self.assertEqual(simulate('conversion')['repairs'], 0)

    def test_single_warning_and_no_routine_reboot(self):
        for case in ('conversion', 'battery', 'desktop', 'patch', 'interrupted', 'update'):
            result = simulate(case)
            self.assertEqual(sum(row['operation'] == WARNING for row in result['steps']), 1)
            self.assertEqual(max(row['boot'] for row in result['steps']), 1)

    def test_fallback_and_no_automatic_promotion(self):
        trial = simulate('kernel-trial')
        self.assertEqual(trial['state']['running'], 'system-kernel v0.1')
        self.assertEqual(trial['state']['default'], 'Linux-libre')
        recovery = simulate('fallback')
        self.assertEqual(recovery['state']['running'], 'Linux-libre')
        self.assertIn('fallback', recovery['steps'][-1]['choice']['reasons'])

    def test_update_and_patch_failure_remain_visible(self):
        for case in ('pause', 'bad-release'):
            self.assertEqual(simulate(case)['state']['release'], 'original')
        self.assertEqual(simulate('patch-failed')['state']['patch'], 'unresolved')
        self.assertEqual(simulate('patch')['state']['patch'], 'verified')

    def test_broken_wire_holds_only_dependent_work(self):
        view = Debugger('kernel-trial')
        view.move(21)
        view.handle('x')
        self.assertEqual(view.run['outcome'], 'held')
        self.assertEqual(view.here['facts']['security-guardian'], 'unknown')
        self.assertEqual(view.here['facts']['power'], 'external')
        self.assertEqual(view.here['state']['running'], 'Linux-libre')
        self.assertTrue(view.diff())
        view.handle('r')
        self.assertEqual(view.run['outcome'], 'trial')
        self.assertFalse(view.diff())

    def test_default_case_and_private_recovery_display(self):
        self.assertEqual(simulate()['case'], 'backend')
        view = Debugger()
        self.assertEqual(view.case, 'backend')
        view.load('history-repair')
        view.handle('end')
        view.handle('4')
        screen = '\n'.join(text for style, text in layout(view, 80, 24))
        self.assertIn('Private history', screen)
        self.assertIn('restored', screen)
        self.assertNotIn('Guest checkpoint', screen)

    def test_step_by_instruction_block_and_breakpoint(self):
        view = Debugger('conversion')
        view.handle('b')
        self.assertEqual(view.index, 2)
        view.handle('B')
        self.assertEqual(view.index, 0)
        view.handle('right')
        view.handle('p')
        view.handle('home')
        view.handle('c')
        self.assertEqual(view.index, 1)
        view.handle('c')
        self.assertEqual(view.index, len(view.steps) - 1)
        view.handle('left')
        self.assertEqual(view.index, len(view.steps) - 2)

    def test_wire_value_and_duration(self):
        self.assertRaises(ValueError, injection, 'security-guardian', 0, 'external')
        self.assertRaises(ValueError, injection, 'system', -1, 'unknown')
        self.assertRaises(ValueError, injection, 'power', 1, 'external', 0)
        edited = simulate('conversion', injection('power', 1, 'battery', 2))
        self.assertEqual(edited['steps'][1]['facts']['power'], 'battery')
        self.assertEqual(edited['steps'][3]['facts']['power'], 'external')

    def test_terminal_geometry(self):
        view = Debugger('fallback')
        view.handle('end')
        view.handle('e')
        for width, height in ((20, 6), (70, 21), (80, 24), (120, 32)):
            for key in ('1', '2', '3', '4'):
                view.handle(key)
                rows = layout(view, width, height)
                self.assertLessEqual(len(rows), height)
                self.assertTrue(all(len(line) < width for style, line in rows))
                self.assertTrue('REHEARSAL' in rows[0][1] or width < 70)

    def test_independent_contributors_to_a_hold(self):
        inputs = dict(GOOD, power='battery', memory='low')
        report = explain(inputs)
        self.assertEqual(report['optional_work'], 'hold')
        self.assertEqual([item['wire'] for item in report['contributors']], ['power', 'memory'])
        self.assertTrue(all(item['remaining'] for item in report['contributors']))
        self.assertEqual(inputs['memory'], 'low')
        self.assertEqual(explain(GOOD)['contributors'], [])
        self.assertTrue(explanation_lines(report))

    def test_missing_wire_is_named(self):
        values = dict(GOOD)
        del values['security-guardian']
        report = explain(values)
        self.assertEqual(report['contributors'][0]['wire'], 'security-guardian')
        self.assertEqual(report['contributors'][0]['observed'], 'unknown')



class WireTests(unittest.TestCase):
    def test_each_fault_at_every_instruction(self):
        report = exercise_faults()
        self.assertTrue(report['simulation'])
        self.assertEqual(len(report['cases']), len(CASES))
        self.assertEqual(report['tests'], sum(len(simulate(case)['steps']) for case in CASES) * 12)

    def test_fault_cli(self):
        result = subprocess.run([sys.executable, '-I', ROOT / 'system-console', 'fault-test',
                                 'fallback', '--json'], text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), exercise_faults('fallback'))
        self.assertRaises(ValueError, exercise_faults, 'unsupported')

    def test_plain_and_json(self):
        def command(*args):
            return subprocess.run([sys.executable, '-I', ROOT / 'system-console', 'simulate',
                                   *args], text=True, capture_output=True, timeout=15)
        report = command('all', '--json')
        self.assertEqual(report.returncode, 0, report.stderr)
        self.assertTrue(all(row['matches'] for row in json.loads(report.stdout)['cases']))
        self.assertEqual(command('all', '--at', '0').returncode, 2)
        self.assertEqual(command('all', '--duration', '0').returncode, 2)
        case = command('kernel-trial', '--wire', 'security-guardian', '--at', '22')
        self.assertEqual(case.returncode, 0, case.stderr)
        self.assertIn('Simulated outcome    held', case.stdout)
        self.assertEqual(command('kernel-trial', '--wire', 'power', '--at', '0').returncode, 2)


if __name__ == '__main__':
    unittest.main()
