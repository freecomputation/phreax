"""Exercise desktop changes with in-memory settings, never the current MATE session."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / 'desktop'))
sys.path.insert(0, str(Path(__file__).resolve().parent / 'terminal_core'))
from desktop_profile import PANEL_ID, TERMINAL_KEYS, Profile, compact, launch_entry, palette, variant
from shell_workspace import INK, PAPER, ansi_colors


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
        self.bottom = 'test'
        self.default_terminal = None
        self.store = Memory({'gtk-theme': 'original', 'size': 46})
        self.keys = {'gtk': (self.store, 'gtk-theme'), 'size/test': (self.store, 'size')}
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
    def test_switch_themes_and_restore_implicit_defaults(self):
        profile = NoIO()
        profile.stage(dict(profile.panel_changes(), gtk='Trinity-black'))
        profile.keep()
        profile.stage({'gtk': 'Trinity-white'})
        profile.keep()
        self.assertEqual(profile.store.values, {'size': 32, 'gtk-theme': 'Trinity-white'})
        profile.restore()
        self.assertEqual(profile.store.values, {})

    def test_preview_cancel_and_restore_keep_user_changes(self):
        profile = NoIO()
        profile.store.values['size'] = 42
        profile.stage(dict(profile.panel_changes(), gtk='Trinity-blue'))
        profile.keep()
        profile.stage({'gtk': 'Trinity-white'})
        profile.revert_trial()
        self.assertEqual(profile.store.values['gtk-theme'], 'Trinity-blue')
        profile.store.values['gtk-theme'] = 'chosen later'
        profile.restore()
        self.assertEqual(profile.store.values, {'size': 42, 'gtk-theme': 'chosen later'})

    def test_locked_key_blocks_before_any_edit(self):
        profile = NoIO()
        profile.store.locked.add('gtk-theme')
        self.assertRaises(ValueError, profile.stage, {'size/test': 32, 'gtk': 'new'})
        self.assertFalse(profile.store.values)

    def test_partial_failure_unwinds(self):
        profile = NoIO()
        profile.store.reject = 'gtk-theme'
        self.assertRaises(ValueError, profile.stage, {'size/test': 32, 'gtk': 'new'})
        self.assertFalse(profile.store.values)
        self.assertNotIn('trial', profile.state)

    def test_registration_is_idempotent_and_removes_just_our_launcher(self):
        profile = NoIO()
        self.assertTrue(profile.attach('/app/desktop-hub.desktop'))
        self.assertTrue(profile.attach('/app/desktop-hub.desktop'))
        key = 'object-id-list'
        self.assertEqual(profile.general.values[key], ['clock', 'windows', PANEL_ID])
        profile.general.values[key].append('network')
        profile.detach()
        self.assertEqual(profile.general.values[key], ['clock', 'windows', 'network'])
        self.assertFalse(profile.objects[PANEL_ID].values)

    def test_temporary_launcher_does_not_survive_a_keep_or_cancel(self):
        for keep in (False, True):
            profile = NoIO()
            profile.stage({'gtk': 'Trinity-blue'})
            profile.state['trial_launcher'] = True
            self.assertTrue(profile.attach('/preview/hub.desktop'))
            if keep:
                profile.keep()
            profile.revert_trial()
            self.assertNotIn('launcher', profile.state)
            self.assertNotIn('trial_launcher', profile.state)
            self.assertNotIn(PANEL_ID, profile.general.get_strv('object-id-list'))
            self.assertEqual(profile.store.get_string('gtk-theme'),
                             'Trinity-blue' if keep else 'original')

    def test_protect_existing_panel_object(self):
        profile = NoIO()
        profile.panel_object(PANEL_ID).set_string('launcher-location', 'my-program')
        self.assertFalse(profile.attach('/app/desktop-hub.desktop'))
        profile.detach()
        self.assertEqual(profile.objects[PANEL_ID].get_string('launcher-location'), 'my-program')

    def test_missing_or_locked_panel(self):
        profile = NoIO()
        profile.general.values['locked-down'] = True
        self.assertFalse(profile.attach('launch'))
        self.assertEqual(profile.panel_changes(), {})
        profile.bottom = None
        self.assertFalse(profile.attach('launch'))
        self.assertEqual(profile.panel_changes(), {})

    def test_bottom_background_preview_preserves_image_color_and_other_panels(self):
        for setting in ('color', 'image'):
            profile = NoIO()
            panel = Memory()
            panel.values = {'type': setting, 'color': '#123456', 'image': 'original.png'}
            original = dict(panel.values)
            other = Memory({'type': 'image'})
            profile.keys['background/test'] = (panel, 'type')
            profile.keys['background/another'] = (other, 'type')
            profile.stage(profile.panel_changes())
            self.assertEqual(panel.get_string('type'), 'none')
            self.assertFalse(other.values)
            profile.revert_trial()
            self.assertEqual(panel.values, original)
            panel.locked.add('type')
            self.assertNotIn('background/test', profile.panel_changes())

    def test_restoring_respects_manual_background_change(self):
        profile = NoIO()
        base = Memory({'type': 'image'})
        profile.keys['background/test'] = (base, 'type')
        profile.stage(profile.panel_changes())
        profile.keep()
        base.set_string('type', 'color')
        profile.restore()
        self.assertEqual(base.get_string('type'), 'color')

    def test_color_change_preserves_command_profile_and_later_edits(self):
        profile = NoIO()
        profile.default_terminal = 'main'
        terminal = Memory({'use-theme-colors': True, 'bold-color-same-as-fg': True})
        terminal.values = {'custom-command': '/bin/bash', 'palette': 'old'}
        other = Memory()
        for key in TERMINAL_KEYS:
            profile.keys['terminal/main/' + key] = (terminal, key)
            profile.keys['terminal/other/' + key] = (other, key)
        for selection in ('blue', 'white'):
            profile.stage(profile.workspace_changes(selection))
            profile.keep()
            self.assertEqual(terminal.get_string('foreground-color'), INK[selection])
            self.assertEqual(terminal.get_string('background-color'), PAPER[selection])
            self.assertEqual(terminal.get_string('palette').split(':'), ansi_colors(selection))
            self.assertEqual(terminal.values['use-theme-colors'], False)
            self.assertNotIn('bold-color-same-as-fg', terminal.values)
        self.assertFalse(other.values)
        terminal.set_string('foreground-color', 'chosen later')
        profile.restore()
        self.assertEqual(terminal.values, {'foreground-color': 'chosen later',
                                           'palette': 'old', 'custom-command': '/bin/bash'})

    def test_terminal_is_optional_and_locked_colors_skip_the_whole_group(self):
        profile = NoIO()
        self.assertFalse(profile.terminal_changes('black'))
        terminal = Memory()
        profile.default_terminal = 'main'
        for key in TERMINAL_KEYS:
            profile.keys['terminal/main/' + key] = (terminal, key)
        terminal.locked.add('palette')
        self.assertFalse(profile.terminal_changes('black'))
        self.assertEqual(profile.workspace_changes('black'), {'size/test': 32})

    def test_height_respects_compact_and_accessible_panels(self):
        self.assertEqual([compact(i) for i in (24, 32, 36, 46, 64)], [24, 32, 32, 32, 64])

    def test_variant_is_one_pass_even_on_white(self):
        data = '#10171e #d9e6e9 #15202a'
        self.assertEqual(palette(data, 'white'), '#f0f4f4 #203147 #e3ecf0')
        self.assertEqual(palette(data, 'Trinity-blue-31a'), '#111526 #e0e4fa #171d33')
        self.assertEqual(palette(data, 'Trinity'), data)
        self.assertEqual(variant('none'), 'black')

    def test_session_launcher_preserves_the_fixed_argument(self):
        text = 'Exec=/usr/bin/desktop-hub --session\nTryExec=/usr/bin/desktop-hub\n'
        root = Path('/area with spaces')
        self.assertEqual(launch_entry(text, root),
                         'Exec="/area with spaces/desktop-hub" --session\n'
                         'TryExec=/area with spaces/desktop-hub\n')
        for bad in ('relative', '/with%f', '/evil" gap', '/next\nExec=x'):
            self.assertRaises(ValueError, launch_entry, text, Path(bad))


if __name__ == '__main__':
    unittest.main()
