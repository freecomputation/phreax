"""Offline tests for Gilead. All changes are in a simulated workstation."""

import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'gilead_core'))

from layout import layout
from playback import Debugger
from rehearsal import CASES, WARNING, simulate
from wires import BLOCKS, WIRES, injection


def check_faults(case, wire, fault='disconnected'):
    before = simulate(case)
    count = 0
    for i in range(len(before['steps'])):
        edited = simulate(case, injection(wire, i, fault))
        if before['steps'][:i] != edited['steps'][:i]:
            raise AssertionError('an edit changed an earlier instruction')
        for row in edited['steps'][i:]:
            if row['facts'][wire] != 'unknown':
                raise AssertionError('missing evidence survived')
            if row['requires_ready'] and (row['changed'] or row['kind'] != 'hold'):
                raise AssertionError('a dependent write ran without evidence')
            if row['state']['default'] != 'Linux-libre' or row['state']['files'] != 'preserved':
                raise AssertionError('fallback or user files changed')
        count += 1
    return count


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
                self.assertIn(row['block'], BLOCKS.values())
                if row['requires_ready'] and row['changed']:
                    self.assertEqual(row['choice']['optional_work'], 'allow')

    def test_recovery_and_cancellation(self):
        for case in ('bad-package', 'persistent'):
            self.assertEqual(simulate(case)['state']['system'], 'Trisquel')
        for case in ('cancel', 'no-backup', 'noqed'):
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
        trial = simulate('king')
        self.assertEqual(trial['state']['running'], 'King v0.1')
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
        view = Debugger('king')
        view.move(21)
        view.handle('x')
        self.assertEqual(view.run['outcome'], 'held')
        self.assertEqual(view.here['facts']['noqed'], 'unknown')
        self.assertEqual(view.here['facts']['power'], 'external')
        self.assertEqual(view.here['state']['running'], 'Linux-libre')
        self.assertTrue(view.diff())
        view.handle('r')
        self.assertEqual(view.run['outcome'], 'trial')
        self.assertFalse(view.diff())

    def test_step_by_instruction_block_and_breakpoint(self):
        view = Debugger()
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
        self.assertRaises(ValueError, injection, 'noqed', 0, 'external')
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


class WireTests(unittest.TestCase):
    def test_each_fault_at_every_instruction(self):
        count = 0
        for case in CASES:
            for wire in WIRES:
                for fault in ('disconnected', 'stale'):
                    count += check_faults(case, wire, fault)
        self.assertEqual(count, sum(len(simulate(case)['steps']) for case in CASES) * 12)

    def test_plain_and_json(self):
        def command(*args):
            return subprocess.run([sys.executable, '-I', ROOT / 'system-console', 'simulate',
                                   *args], text=True, capture_output=True, timeout=15)
        report = command('all', '--json')
        self.assertEqual(report.returncode, 0, report.stderr)
        self.assertTrue(all(row['matches'] for row in json.loads(report.stdout)['cases']))
        case = command('king', '--wire', 'noqed', '--at', '22')
        self.assertEqual(case.returncode, 0, case.stderr)
        self.assertIn('Simulated outcome    held', case.stdout)
        self.assertEqual(command('king', '--wire', 'power', '--at', '0').returncode, 2)


if __name__ == '__main__':
    unittest.main()
