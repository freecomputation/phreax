"""Restore the native MATE desktop without touching Trinity's system services."""

import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

PANEL_ID = 'trinity-desktop-hub'
HUB_ID = 'org.freecomputation.Trinity.DesktopHub'
WALLPAPER_ID = 'org.freecomputation.Trinity.DesktopTerminal'
LINKS = ('desktop-hub.desktop', 'desktop-terminal.desktop', 'desktop-session.desktop')
TERMINAL_KEYS = ('foreground-color', 'background-color', 'palette',
                 'bold-color-same-as-fg', 'use-theme-colors')


def managed_theme(name):
    return isinstance(name, str) and re.fullmatch(
        r'Trinity(?:-(?:black|white|blue)(?:-[0-9a-f]{16})?)?', name) is not None


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def write_file(path, data):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def change(setting, key, value):
    if value is None:
        setting.reset(key)
    elif type(value) is bool:
        if not setting.set_boolean(key, value):
            raise ValueError('MATE declined ' + key)
    elif type(value) is int:
        if not setting.set_int(key, value):
            raise ValueError('MATE declined the panel size')
    elif isinstance(value, str):
        if not setting.set_string(key, value):
            raise ValueError('MATE declined ' + key)
    else:
        raise ValueError('invalid desktop preference')


def original(setting, key):
    value = setting.get_user_value(key)
    return value.unpack() if value is not None else None


def rollback(settings, edits):
    """Undo only the recorded values that still belong to the desktop trial."""
    if not isinstance(edits, dict):
        raise ValueError('unrecognized desktop change record')
    targets = []
    for name, pair in reversed(list(edits.items())):
        if name not in settings:
            continue
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError('invalid desktop setting record')
        before, applied = pair
        setting, key = settings[name]
        current = original(setting, key)
        if current is None or type(current) is not type(applied) or current != applied:
            continue
        if before is not None and type(before) is not type(applied):
            raise ValueError('invalid saved value for ' + key)
        if not setting.is_writable(key):
            raise ValueError('unlock ' + key + ' before restoring')
        targets.append((setting, key, before, applied))
    for setting, key, before, applied in targets:
        if original(setting, key) == applied:
            change(setting, key, before)
            if original(setting, key) != before:
                raise ValueError('MATE did not restore ' + key)


def restore_themes(settings):
    # Early packages replaced only these three keys and kept no prior names.
    # Reset Trinity overrides to the local distribution defaults. Preserve
    # every other selection, including custom themes and mixed settings.
    reset = []
    for name in ('gtk', 'icons', 'windows'):
        setting, key = settings[name]
        current = setting.get_string(key)
        if not managed_theme(current):
            continue
        default = setting.get_default_value(key)
        if default is None or not default.unpack() or managed_theme(default.unpack()):
            raise ValueError('no native default for ' + key)
        if not setting.is_writable(key):
            raise ValueError('unlock ' + key + ' before restoring')
        reset.append((setting, key, current, default.unpack()))
    for setting, key, current, native in reset:
        if setting.get_string(key) == current:
            setting.reset(key)
            if setting.get_string(key) != native:
                raise ValueError('MATE did not restore ' + key)
    return len(reset)


class Profile:
    def __init__(self):
        from gi.repository import Gio, GLib

        self.gio = Gio
        self.data = Path(GLib.get_user_data_dir())
        config = Path(GLib.get_user_config_dir())
        self.managed = config / 'trinity' / 'desktop.json'
        self.links = {k: self.data / 'applications' / k for k in LINKS[:2]}
        self.links[LINKS[2]] = config / 'autostart' / LINKS[2]
        self.general = self.settings('org.mate.panel')
        self.interface = self.settings('org.mate.interface')
        self.keys = {'gtk': (self.interface, 'gtk-theme'), 'icons': (self.interface, 'icon-theme'),
                     'windows': (self.settings('org.mate.Marco.general'), 'theme')}
        source = self.gio.SettingsSchemaSource.get_default()
        schema = source.lookup('org.mate.terminal.profile', True)
        if (schema and source.lookup('org.mate.terminal.global', True)
                and all(schema.has_key(key) for key in TERMINAL_KEYS)):
            terminal = self.settings('org.mate.terminal.global')
            # The default profile may have changed since the preview.
            for token in terminal.get_strv('profile-list'):
                if not re.fullmatch(r'[a-zA-Z0-9_.-]+', token) or token in ('.', '..'):
                    continue
                path = '/org/mate/terminal/profiles/' + token + '/'
                profile = self.settings('org.mate.terminal.profile', path)
                for key in TERMINAL_KEYS:
                    self.keys['terminal/' + token + '/' + key] = (profile, key)
        for panel_id in self.general.get_strv('toplevel-id-list'):
            if not re.fullmatch(r'[a-zA-Z0-9_-]+', panel_id):
                continue
            path = '/org/mate/panel/toplevels/' + panel_id + '/'
            panel = self.settings('org.mate.panel.toplevel', path)
            self.keys['size/' + panel_id] = (panel, 'size')
            self.keys['background/' + panel_id] = (panel.get_child('background'), 'type')
        self.state = {}

    def settings(self, name, path=None):
        source = self.gio.SettingsSchemaSource.get_default()
        schema = source.lookup(name, True)
        if schema is None:
            raise ValueError('MATE schema unavailable: ' + name)
        return self.gio.Settings.new_full(schema, None, path)

    def __enter__(self):
        self.managed.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if self.managed.is_symlink():
            raise ValueError('preserving a linked desktop record')
        self.lock = self.managed.with_suffix('.lock').open('a')
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if self.managed.exists():
                self.state = json.loads(self.managed.read_text('utf-8'))
                if not isinstance(self.state, dict) or self.state.get('format') != 1:
                    raise ValueError('unrecognized desktop state')
        except BaseException:
            self.lock.close()
            raise
        return self

    def __exit__(self, *_):
        self.lock.close()

    def save(self):
        self.state['format'] = 1
        write_file(self.managed, (json.dumps(self.state, indent=2) + '\n').encode())

    def panel_object(self, name):
        return self.settings('org.mate.panel.object', '/org/mate/panel/objects/' + name + '/')

    def detach(self):
        location = self.state.get('launcher')
        if not location:
            return
        obj = self.panel_object(PANEL_ID)
        if (obj.get_string('object-type') != 'launcher'
                or obj.get_string('launcher-location') != location):
            return
        key = 'object-id-list'
        ids = list(self.general.get_strv(key))
        if PANEL_ID in ids:
            if not self.general.set_strv(key, [i for i in ids if i != PANEL_ID]):
                raise ValueError('the panel layout is locked')
            self.gio.Settings.sync()
            if PANEL_ID in self.general.get_strv(key):
                raise ValueError('MATE did not remove the old panel launcher')
        for k in ('launcher-location', 'position', 'toplevel-id', 'object-type'):
            obj.reset(k)
        self.gio.Settings.sync()

    def restore(self):
        entries = self.state.get('entries', {})
        if not isinstance(entries, dict):
            raise ValueError('unrecognized desktop entry record')
        # The interrupted trial is newer than the last accepted appearance.
        rollback(self.keys, self.state.get('trial', {}))
        rollback(self.keys, self.state.get('changes', {}))
        resets = restore_themes(self.keys)
        self.gio.Settings.sync()
        self.detach()
        for name, path in self.links.items():
            expected = entries.get(name)
            if not expected:
                continue
            if path.is_symlink():
                print('NOTE  Preserved a linked user entry: ' + name)
            elif path.is_file():
                if checksum(path.read_bytes()) == expected:
                    path.unlink()
                else:
                    print('NOTE  Preserved an edited user entry: ' + name)
        # Older /etc/xdg/autostart/desktop-session.desktop checks this flag.
        # Do not change the separate system-coordinator autostart entry.
        self.state = {'disabled': True}
        self.save()
        return resets

    def report(self):
        for name in ('gtk', 'icons', 'windows'):
            setting, key = self.keys[name]
            print('%-10s %s' % (name, setting.get_string(key)))


def dismiss_hub(windows, owner, timestamp):
    """Only ask the launcher's own top-level search window to close."""
    if not owner:
        return False
    titles = ('Trinity  /  desktop-hub', 'desktop-hub', 'Trinity Tasks')
    for window in windows:
        if (window.get_pid() == owner and window.get_name() in titles
                and window.get_transient() is None):
            window.close(timestamp)
            return True
    return False


def close_hub(gio, glib):
    # The search window has its own application ID. The wallpaper protocol
    # cannot reach it, and a title alone could match an unrelated window.
    try:
        bus = gio.bus_get_sync(gio.BusType.SESSION, None)
        reply = bus.call_sync('org.freedesktop.DBus', '/org/freedesktop/DBus',
                              'org.freedesktop.DBus', 'GetConnectionUnixProcessID',
                              glib.Variant('(s)', (HUB_ID,)), glib.VariantType.new('(u)'),
                              gio.DBusCallFlags.NONE, 1500, None)
    except glib.Error:
        return  # No registered launcher in this session.
    try:
        import gi
        gi.require_version('Gtk', '3.0')
        gi.require_version('Gdk', '3.0')
        gi.require_version('Wnck', '3.0')
        from gi.repository import Gdk, Gtk, Wnck

        display = Gdk.Display.get_default()
        screen = Wnck.Screen.get_default() if display else None
        if screen is not None:
            screen.force_update()
            if dismiss_hub(screen.get_windows(), reply.unpack()[0], Gtk.get_current_event_time()):
                display.flush()
                print('Requested closure of the desktop-hub search window.')
                return
    except (ImportError, ValueError, glib.Error):
        pass
    print('If the desktop-hub window is open, click the search field and press Esc.')


def wallpaper_request(gio, action):
    """Send the old single-instance protocol. Without an owner, do nothing."""
    app = gio.Application(application_id=WALLPAPER_ID,
                          flags=gio.ApplicationFlags.HANDLES_COMMAND_LINE)
    app.connect('command-line', lambda *_: 0)
    return app.run(['desktop-terminal', action])


def stop_wallpaper(gio):
    result = wallpaper_request(gio, 'stop')
    if result == 1:
        wallpaper_request(gio, 'panel-off')
        print('NOTE  Desktop shells are still open. Save your work and type exit in each.')
        print('      Then run ./desktop-hub --restore again from MATE Terminal.')
    elif result:
        raise ValueError('could not contact the old desktop terminal')
    return result


def command(restore):
    if os.getuid() == 0 or os.geteuid() != os.getuid() or os.getgid() != os.getegid():
        raise SystemExit('Run this as the desktop user without sudo.')
    if (not os.environ.get('DISPLAY') or not os.environ.get('DBUS_SESSION_BUS_ADDRESS')
            or 'mate' not in os.environ.get('XDG_CURRENT_DESKTOP', '').lower().split(':')):
        raise SystemExit('Use MATE Terminal in your local MATE session.')
    try:
        from gi.repository import GLib
    except ImportError:
        raise SystemExit('The desktop restore needs python3-gi.')
    try:
        profile = Profile()
        if not restore:
            profile.report()
            print('Read only. No changes made.')
            return 0
        with profile:
            count = profile.restore()
        print('Restored managed MATE settings. Legacy theme overrides reset: %d' % count)
        profile.report()
        close_hub(profile.gio, GLib)
        result = stop_wallpaper(profile.gio)
        if not result:
            print('Desktop wallpaper terminal stopped or already absent.')
        return result
    except BlockingIOError:
        raise SystemExit('A desktop preview is still active. Let it finish, then retry.')
    except (OSError, ValueError, TypeError, GLib.Error) as error:
        raise SystemExit('Desktop restore: ' + str(error))


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restore', action='store_true', help='restore the native MATE desktop')
    raise SystemExit(command(parser.parse_args().restore))
