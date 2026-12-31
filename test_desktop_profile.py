"""Exercise desktop changes with in-memory settings, never the current MATE session."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / 'desktop'))
from desktop_profile import PANEL_ID, Profile, dismiss_hub, managed_theme, stop_wallpaper


class Value:
    def __init__(self, data):
        self.data = data

    def unpack(self):
        return self.data


class Memory:
    def __init__(self, default=None):
        self.values = {}
        self.default = default or {}
        self.locked = set()
        self.reject = None

    def get_default_value(self, key):
        return Value(self.default.get(key))

    def get_user_value(self, key):
        return Value(self.values[key]) if key in self.values else None

    def get_value(self, key):
        return Value(self.values.get(key, self.default.get(key)))

    def is_writable(self, key):
        return key not in self.locked

    def reset(self, key):
        self.values.pop(key, None)

    def get_string(self, key):
        return self.get_value(key).unpack() or ''

    def set_string(self, key, value):
        if self.reject == key or key in self.locked:
            return False
        self.values[key] = value
        return True

    get_boolean = get_int = get_strv = get_string
    set_boolean = set_int = set_strv = set_string


class NoIO(Profile):
    def __init__(self):
        self.state = {}
        self.general = Memory({'object-id-list': ['clock', 'windows']})
        self.store = Memory({'gtk-theme': 'Light', 'icon-theme': 'Folders', 'theme': 'Frame', 'size': 46})
        self.keys = {'gtk': (self.store, 'gtk-theme'), 'size/test': (self.store, 'size'),
                     'icons': (self.store, 'icon-theme'), 'windows': (self.store, 'theme')}
        self.objects = {}
        self.gio = self
        self.Settings = self
        self.links = {}

    def save(self):
        pass

    def sync(self):
        pass

    def panel_object(self, name):
        return self.objects.setdefault(name, Memory())


class ProfileTests(unittest.TestCase):
    def test_legacy_package_restores_distribution_defaults_only(self):
        profile = NoIO()
        profile.store.values = {'gtk-theme': 'Trinity', 'theme': 'Trinity',
                                'icon-theme': 'Trinity', 'size': 46, 'picture': 'my wallpaper'}
        self.assertEqual(profile.restore(), 3)
        self.assertEqual(profile.store.values, {'size': 46, 'picture': 'my wallpaper'})
        self.assertEqual(profile.store.get_string('theme'), 'Frame')
        self.assertTrue(profile.state['disabled'])
        self.assertEqual(profile.restore(), 0)

    def test_only_generated_theme_names_are_recognized(self):
        for value in ('Trinity', 'Trinity-white', 'Trinity-blue-5a21d54f491719b5'):
            self.assertTrue(managed_theme(value))
        for value in ('Trinity-MyTheme', 'Trinity-black-cafe', 'User-Trinity', 'Other', None):
            self.assertFalse(managed_theme(value))

    def test_saved_settings_and_interrupted_preview(self):
        profile = NoIO()
        profile.store.values = {'gtk-theme': 'Trinity-white', 'icon-theme': 'Trinity-blue',
                                'theme': 'Trinity-blue', 'size': 32}
        profile.state = {'trial': {'gtk': ['Trinity-blue', 'Trinity-white']},
                         'changes': {'gtk': ['My own GTK', 'Trinity-blue'],
                                     'icons': [None, 'Trinity-blue'],
                                     'windows': ['Trinity', 'Trinity-blue'],
                                     'size/test': [46, 32]}}
        self.assertEqual(profile.restore(), 1)
        self.assertEqual(profile.store.values, {'gtk-theme': 'My own GTK', 'size': 46})

    def test_later_user_selections_survive(self):
        profile = NoIO()
        profile.store.values = {'gtk-theme': 'My theme', 'icon-theme': 'Blue',
                                'theme': 'Trinity', 'size': 51}
        profile.state['changes'] = {'gtk': [None, 'Trinity-blue'], 'size/test': [46, 32]}
        profile.restore()
        self.assertEqual(profile.store.values,
                         {'gtk-theme': 'My theme', 'icon-theme': 'Blue', 'size': 51})

    def test_panel_background_and_terminal_restore(self):
        profile = NoIO()
        panel = Memory()
        panel.values = {'type': 'none', 'image': 'original.png', 'color': '#123456'}
        term = Memory()
        term.values = {'palette': 'new', 'use-theme-colors': False,
                       'foreground-color': 'edited', 'custom-command': '/bin/bash'}
        profile.keys['background/test'] = (panel, 'type')
        edits = {'background/test': ['image', 'none']}
        for key, before, applied in (('palette', 'old', 'new'),
                                     ('use-theme-colors', True, False),
                                     ('foreground-color', 'old', 'themed')):
            name = 'terminal/main/' + key
            profile.keys[name] = (term, key)
            edits[name] = [before, applied]
        profile.state['changes'] = edits
        profile.restore()
        self.assertEqual(panel.values, {'type': 'image', 'image': 'original.png', 'color': '#123456'})
        self.assertEqual(term.values, {'palette': 'old', 'use-theme-colors': True,
                                      'foreground-color': 'edited', 'custom-command': '/bin/bash'})

    def test_only_the_owned_launcher_is_removed(self):
        profile = NoIO()
        profile.general.values['object-id-list'] = ['clock', PANEL_ID, 'windows', 'network']
        profile.state['launcher'] = '/path/to/desktop-hub.desktop'
        obj = profile.panel_object(PANEL_ID)
        obj.values = {'object-type': 'launcher', 'launcher-location': profile.state['launcher'],
                      'position': 88, 'toplevel-id': 'bottom'}
        profile.restore()
        self.assertEqual(profile.general.get_strv('object-id-list'), ['clock', 'windows', 'network'])
        self.assertFalse(obj.values)

    def test_repurposed_launcher_stays(self):
        profile = NoIO()
        profile.general.values['object-id-list'] = [PANEL_ID]
        profile.state['launcher'] = 'old'
        obj = profile.panel_object(PANEL_ID)
        obj.values = {'object-type': 'launcher', 'launcher-location': 'mine'}
        profile.restore()
        self.assertIn(PANEL_ID, profile.general.get_strv('object-id-list'))
        self.assertEqual(obj.get_string('launcher-location'), 'mine')

    def test_locked_setting_keeps_the_record_for_retry(self):
        profile = NoIO()
        profile.store.locked.add('size')
        profile.store.values['size'] = 32
        profile.state['changes'] = {'size/test': [46, 32]}
        self.assertRaises(ValueError, profile.restore)
        self.assertIn('changes', profile.state)
        self.assertEqual(profile.store.get_int('size'), 32)

    def test_invalid_saved_value_never_sets_another_type(self):
        profile = NoIO()
        profile.store.values['size'] = 32
        profile.state['changes'] = {'size/test': ['big', 32]}
        self.assertRaises(ValueError, profile.restore)
        self.assertEqual(profile.store.get_int('size'), 32)

    def test_malformed_entry_record_is_preserved(self):
        profile = NoIO()
        profile.store.values['theme'] = 'Trinity'
        profile.state = {'entries': []}
        self.assertRaises(ValueError, profile.restore)
        self.assertEqual(profile.store.get_string('theme'), 'Trinity')
        self.assertEqual(profile.state, {'entries': []})

    def test_linked_entries_are_never_followed(self):
        class Link:
            def is_symlink(self):
                return True

        profile = NoIO()
        profile.links['desktop-session.desktop'] = Link()
        profile.state = {'entries': {'desktop-session.desktop': 'saved'}}
        self.assertEqual(profile.restore(), 0)

    def test_only_close_the_registered_hub_search_window(self):
        class Window:
            def __init__(self, pid, name, parent=None):
                self.pid = pid
                self.name = name
                self.parent = parent
                self.closed = None

            def get_pid(self):
                return self.pid

            def get_name(self):
                return self.name

            def get_transient(self):
                return self.parent

            def close(self, stamp):
                self.closed = stamp

        title = 'Trinity  /  desktop-hub'
        others = [Window(12, title), Window(9, 'desktop-terminal'),
                  Window(9, title, 'parent'), Window(0, title)]
        self.assertFalse(dismiss_hub(others, 0, 123))
        self.assertFalse(dismiss_hub(others, 9, 123))
        hub = Window(9, title)
        self.assertTrue(dismiss_hub(others + [hub], 9, 123))
        self.assertEqual(hub.closed, 123)
        for window in others:
            self.assertIsNone(window.closed)

    def test_wallpaper_shutdown_never_forces_a_shell_to_exit(self):
        class Session:
            HANDLES_COMMAND_LINE = 1

            def __init__(self):
                self.ApplicationFlags = self
                self.requests = []

            def Application(self, **kwargs):
                return self

            def connect(self, *args):
                pass

            def run(self, args):
                self.requests.append(args[1])
                return 1 if self.busy and args[1] == 'stop' else 0

        for busy in (True, False):
            session = Session()
            session.busy = busy
            self.assertEqual(stop_wallpaper(session), int(busy))
            self.assertEqual(session.requests, ['stop', 'panel-off'] if busy else ['stop'])


if __name__ == '__main__':
    unittest.main()
