"""Pure desktop planning tests. No application, display or user files required."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / 'desktop'))
from workspace_planner import ReturnStack, task_request, window_plan
from workspace_planner import TASKS, TOOLS, describe, dispatch, match, window_index, workspace


class PlannerTests(unittest.TestCase):
    def test_shell_uses_mate_even_if_old_wallpaper_is_installed(self):
        apps = ['desktop-terminal.desktop', 'mate-terminal.desktop']
        self.assertEqual(workspace('shell', apps)['ids'], ['mate-terminal.desktop'])
        self.assertTrue(workspace('shell', apps[:1])['missing'])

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

    def test_current_workspace_uses_frontmost_exact_identity(self):
        entries = {'pluma.desktop': None, 'firefox.desktop': 'Firefox'}
        windows = [('Pluma', '', 10), ('Firefox', '', 20), ('pluma', '', 30),
                   ('not-pluma', '', 40)]
        indexed = window_index(entries, windows)
        self.assertEqual(indexed, {'pluma.desktop': 30, 'firefox.desktop': 20})
        self.assertEqual(describe(workspace('research', entries), indexed)[0], 'resume')
        self.assertEqual(describe(workspace('research', entries), {'pluma.desktop': 30})[0],
                         'resume + open')

    def test_ambiguous_classes_do_not_select_an_arbitrary_window(self):
        entries = {'one.desktop': 'Shared', 'two.desktop': 'Shared',
                   'three.desktop': 'python3', 'system-console.desktop': 'Terminal'}
        self.assertEqual(window_index(entries, [('Shared', '', 1), ('python3', '', 2),
                                                ('Terminal', '', 3)]), {})

    def test_one_task_can_resume_and_open(self):
        plan = workspace('research', ['firefox.desktop', 'pluma.desktop'])
        calls = []
        open_windows = {'firefox.desktop': 1}
        self.assertEqual(dispatch(plan, lambda key: calls.append(
            'resume' if key in open_windows else 'open') is None), plan['ids'])
        self.assertEqual(calls, ['resume', 'open'])

    def test_shell_vocabulary_and_read_only_trial(self):
        self.assertEqual(task_request(['files', '+', 'write']), ('focus', 'files + write'))
        self.assertEqual(task_request(['--plan', 'research']), ('plan', 'research'))
        self.assertEqual(task_request(['-']), ('back', ''))
        for words in (['write', ';', 'ls'], ['file:///etc'], ['--plan'], ['--unknown'],
                      ['write', '+', 'unknown'], ['write', '--folder', '/tmp']):
            self.assertRaises(ValueError, task_request, words)

    def test_plan_pins_selected_windows_and_uses_callers_directory(self):
        plan = workspace('write', ['pluma.desktop', 'caja-browser.desktop'])
        live = {'pluma.desktop': 6, 'caja-browser.desktop': 22}
        self.assertEqual(window_plan(plan, live, [12, 6, 22, 8], True),
                         (['pluma.desktop'], ['caja-browser.desktop'], [12, 8]))
        self.assertEqual(window_plan(plan, live, [12, 6, 22, 8], False),
                         (plan['ids'], [], [12, 8]))
        blocked = workspace('write', [])
        self.assertEqual(window_plan(blocked, {}, [22, 33]), ([], [], []))

    def test_history_separates_desktops_and_skips_user_changes(self):
        history = ReturnStack()
        history.push('a', [3, 2, 1])
        history.push('b', [4])
        history.push('a', [5])
        history.forget(2)
        self.assertEqual(history.pop('a', {1, 3, 5}), [5])
        self.assertEqual(history.pop('a', {1, 2, 3}), [3, 1])
        self.assertEqual(history.pop('a', {4}), [])
        self.assertEqual(history.pop('b', set()), [])
        self.assertFalse(history.frames)

    def test_never_evict_live_return_paths(self):
        history = ReturnStack()
        self.assertFalse(history.push('a', []))
        for i in range(8):
            history.push('a', [i])
        self.assertRaises(ValueError, history.push, 'a', [9])
        history.forget(3)
        self.assertTrue(history.push('a', [9]))
        self.assertEqual(history.pop('a', {9}), [9])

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
