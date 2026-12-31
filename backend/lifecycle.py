"""Manage the current account's opt-in coordinator through the systemd user manager."""

import os
from pathlib import Path
import subprocess

UNIT = 'trinity-coordinator.service'
ACTIONS = ('init', 'start', 'restart', 'stop', 'remove')
PROPERTIES = ('Id', 'LoadState', 'FragmentPath', 'DropInPaths', 'ActiveState', 'SubState',
              'UnitFileState', 'MainPID', 'NeedDaemonReload', 'InvocationID')


def decode_state(output, expected):
    """Reject other fragments and overlays before issuing any service action."""
    fields = {}
    for line in output.splitlines():
        name, mark, value = line.partition('=')
        if not mark or name not in PROPERTIES or name in fields:
            return {'state': 'unknown'}
        fields[name] = value
    if fields.get('Id') != UNIT:
        return {'state': 'unknown'}
    load = fields.get('LoadState')
    active = fields.get('ActiveState')
    if fields.get('DropInPaths'):
        return {'state': 'foreign'}
    if load == 'not-found' and active == 'inactive' and not fields.get('FragmentPath'):
        return {'state': 'absent', 'enabled': False}
    if load != 'loaded' or fields.get('FragmentPath') != expected:
        return {'state': 'foreign'}
    state = {'inactive': 'stopped', 'activating': 'starting', 'deactivating': 'stopping',
             'failed': 'failed', 'active': 'running'}.get(active, 'unknown')
    pid = fields.get('MainPID', '0')
    if not pid.isascii() or not pid.isdigit() or len(pid) > 10:
        return {'state': 'unknown'}
    if state == 'running' and (fields.get('SubState') != 'running' or int(pid) < 2):
        return {'state': 'unknown'}
    return {'state': state, 'enabled': fields.get('UnitFileState') == 'enabled',
            'reload': fields.get('NeedDaemonReload') == 'yes', 'pid': int(pid),
            'invocation': fields.get('InvocationID', '')}


def public_state(state):
    # Process and invocation identifiers are only needed locally for measurements.
    return {key: state[key] for key in ('state', 'enabled', 'reload') if key in state}


def user_config():
    config = Path(os.environ.get('XDG_CONFIG_HOME', ''))
    return config if config.is_absolute() else Path.home() / '.config'


def session_entry():
    name = 'system-coordinator.desktop'
    roots = [user_config()]
    dirs = os.environ.get('XDG_CONFIG_DIRS') or '/etc/xdg'
    roots.extend(Path(d) for d in dirs.split(':') if d.startswith('/'))
    for root in roots:
        item = root / 'autostart' / name
        if item.is_file():
            with item.open(encoding='utf-8') as stream:
                lines = stream.read(16384).splitlines()
            return 'Hidden=true' not in lines and 'X-MATE-Autostart-enabled=false' not in lines
    return False


def systemctl(*args):
    return subprocess.run(['/usr/bin/systemctl', '--user', '--no-pager', '--no-ask-password', *args],
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, timeout=25, check=False,
                          encoding='utf-8', env=dict(os.environ, LC_ALL='C.UTF-8'))


class Service:
    def __init__(self, directory, run=systemctl):
        self.unit = directory / UNIT
        self.run = run
        base = user_config() / 'systemd/user'
        self.links = (base / UNIT, base / 'default.target.wants' / UNIT)

    def status(self):
        try:
            result = self.run('show', '--property=' + ','.join(PROPERTIES), UNIT)
            if result.returncode in (0, 4):
                return decode_state(result.stdout, str(self.unit))
        except (OSError, UnicodeError, subprocess.SubprocessError):
            pass
        return {'state': 'unknown'}

    def require(self, *args):
        result = self.run(*args)
        if result.returncode:
            raise ValueError('user service action failed. Check trinityctl status before retrying')

    def matching_links(self):
        found = []
        for path in self.links:
            if path.is_symlink():
                if path.resolve() != self.unit:
                    raise ValueError('another startup link uses the coordinator name')
                found.append(path)
            elif path.exists():
                raise ValueError('preserving an existing user unit file')
        return found

    def remove_links(self):
        links = self.matching_links()
        for path in reversed(links):
            path.unlink()
        if links:
            self.require('daemon-reload')

    def activate(self, action, before, links):
        if action == 'init' and (not before.get('enabled') or len(links) != 2):
            self.require('enable', str(self.unit))
            if len(self.matching_links()) != 2:
                raise ValueError('could not verify the two user service links')
        if before.get('reload') or before['state'] == 'absent':
            self.require('daemon-reload')
        current = self.status()
        if current['state'] not in ('running', 'stopped', 'failed'):
            raise ValueError('could not verify the selected user unit')
        if action == 'restart':
            self.require('restart', UNIT)
        elif current['state'] != 'running':
            self.require('start', UNIT)

    def change(self, action):
        if action not in ACTIONS:
            raise ValueError('unknown service action')
        if (os.geteuid() == 0 or os.getuid() != os.geteuid() or os.getgid() != os.getegid()):
            raise ValueError('use a regular login account without sudo')
        if self.unit.is_symlink() or not self.unit.is_file():
            raise ValueError('use the complete backend directory')
        before = self.status()
        state = before['state']
        if (state in ('unknown', 'foreign') or
                (state in ('starting', 'stopping') and action not in ('remove', 'stop'))):
            raise ValueError('user service is unavailable, changing or belongs to a different installation')
        links = self.matching_links()
        if state != 'absent' and not links:
            raise ValueError('preserving a unit registered outside this installation')
        if action == 'remove':
            if state not in ('absent', 'stopped'):
                self.require('stop', UNIT)
            # Remove exactly the links to this installation. Leave aliases, user
            # history, other services and the original runtime directory alone.
            self.remove_links()
        elif action == 'stop':
            if state not in ('absent', 'stopped'):
                self.require('stop', UNIT)
        else:
            if action != 'init' and state == 'absent':
                raise ValueError('initialize this user service with trinityctl init first')
            if session_entry():
                raise ValueError('an existing coordinator login entry is present. Keep one startup method')
            try:
                self.activate(action, before, links)
            except (ValueError, OSError, subprocess.SubprocessError):
                # Undo only a fresh, failed activation with a known idle unit.
                # Preserve an existing installation or an ambiguous manager state.
                if (action == 'init' and state == 'absent' and not links
                        and self.status()['state'] in ('absent', 'stopped', 'failed')):
                    self.remove_links()
                raise
        after = self.status()
        if action == 'remove':
            ok = after['state'] == 'absent' and not self.matching_links()
        elif action == 'stop':
            ok = after['state'] in ('stopped', 'absent')
        else:
            ok = after['state'] == 'running' and (action != 'init' or after['enabled'])
        if not ok:
            raise ValueError('could not confirm the user service result. Inspect trinityctl status')
        return public_state(after)
