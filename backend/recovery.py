"""Read the bounded history and preview the coordinator's existing recovery rule."""

import os
import stat

from decision_engine import decide, transition
from event_matrix import pattern
from records import Journal, LIMIT, MAX_BYTES, folder, read_records
from self_repair import eligible

INVALID = (ValueError, TypeError, RecursionError)


def exists(path):
    try:
        path.lstat()
        return True
    except FileNotFoundError:
        return False


def inspect_history():
    root = folder()
    status = {'state': 'empty', 'quarantine': False, 'records': 0}
    rows = []
    try:
        if not exists(root):
            return status, rows
        info = root.lstat()
        if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid()
                or info.st_mode & 0o077):
            return dict(status, state='blocked'), rows
        active = root / 'history.json'
        previous = root / 'history.previous.json'
        status['quarantine'] = exists(root / 'history.damaged.json')
        if not exists(active):
            if status['quarantine'] or exists(previous):
                status['state'] = 'blocked'
            return status, rows
        if not eligible(active.lstat(), os.geteuid(), MAX_BYTES):
            return dict(status, state='blocked'), rows
        try:
            rows = read_records(active)
        except INVALID:
            status['state'] = 'blocked'
            if (not status['quarantine'] and exists(previous)
                    and eligible(previous.lstat(), os.geteuid(), MAX_BYTES)):
                try:
                    if read_records(previous):
                        status['state'] = 'recoverable'
                except INVALID:
                    pass
        else:
            status.update(state='valid', records=len(rows))
    except OSError:
        return dict(status, state='unavailable'), []
    return status, rows


def history(limit):
    if not 1 <= limit <= LIMIT:
        raise ValueError('history limit must be from 1 to 32')
    status, rows = inspect_history()
    changes = []
    previous = None
    last_boot = None
    for row in rows:
        decision = decide(row['facts'], row['remaining'])
        if last_boot != row['boot']:
            previous = None
        event = transition(previous, decision)
        changes.append(dict(decision, time=row['time'], event=event or 'observed'))
        last_boot, previous = row['boot'], decision
    return {'journal': status, 'patterns': pattern(rows), 'events': changes[-limit:]}


def repair(apply=False):
    status, _ = inspect_history()
    state = status['state']
    action = {'recoverable': 'restore-previous', 'empty': 'none', 'valid': 'none'}.get(state, 'hold')
    report = {'journal': status, 'action': action, 'applied': False}
    if not apply or action != 'restore-previous':
        return report
    if os.geteuid() == 0 or os.getuid() != os.geteuid() or os.getgid() != os.getegid():
        raise ValueError('use a regular login account without sudo')
    try:
        # Reopen under the coordinator's normal writer lock. The read-only
        # plan never grants permission to write a path or select a backup.
        with Journal(repair=True) as journal:
            report['applied'] = journal.recovered
            report['journal'], _ = inspect_history()
            if not journal.recovered:
                report['action'] = 'recheck'
    except BlockingIOError:
        report['action'] = 'busy'
    return report
