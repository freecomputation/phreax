"""Pure desktop planning tests. No application, display or user files required."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / 'desktop'))
from workspace_planner import TASKS, TOOLS, dispatch, match, workspace


class PlannerTests(unittest.TestCase):
    def test_combine_without_duplicates(self):
        apps = ['pluma.desktop', 'caja-browser.desktop', 'abrowser.desktop']
        plan = workspace('Write + research + write', apps)
        self.assertEqual(plan['ids'], apps)
        self.assertEqual(plan['title'], 'Write + Research')
        self.assertFalse(plan['missing'])

    def test_fixed_commands_and_defaults(self):
        apps = [value[0] for value in TOOLS.values()]
        for name in TASKS:
            plan = workspace(name, apps)
            self.assertFalse(plan['missing'])
            self.assertTrue(plan['ids'])
            self.assertTrue(all(key in apps for key in plan['ids']))

    def test_no_launch_when_incomplete(self):
        plan = workspace('write + inspect', ['pluma.desktop', 'system-console.desktop'])
        self.assertEqual(plan['missing'], ['files', 'resources'])
        self.assertEqual(dispatch(plan, lambda key: self.fail('unexpected launch')), [])

    def test_malformed_tasks_are_data(self):
        for name in ('', 'inspect +', 'write + sudo', 'shell;echo', 'shell | files',
                     'shell + $(date)', 'write' + '\n' + 'files', 'write+' * 9 + 'research'):
            self.assertRaises(ValueError, workspace, name, {})

    def test_stable_search(self):
        apps = {'z': 'My Terminal', 'b': 'Terminal Tools', 'a': 'Terminal', 'p': 'Notes'}
        self.assertEqual(match('terminal', apps), ['a', 'b', 'z'])
        self.assertEqual(match(' tools TERM ', apps), ['b'])
        self.assertEqual(match('term', apps, 2), ['a', 'b'])
        self.assertEqual(match('$(foo)', apps), [])

    def test_partial_failure_stops_without_retry(self):
        plan = {'ids': ['one', 'two', 'three'], 'missing': []}
        calls = []

        def open_one(name):
            calls.append(name)
            return name != 'two'

        self.assertEqual(dispatch(plan, open_one), ['one'])
        self.assertEqual(calls, ['one', 'two'])


if __name__ == '__main__':
    unittest.main()
