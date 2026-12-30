"""Low-cost status for the isolated boot lab. No guest or service is started."""

import os
import stat
import sys
import time

from . import forge, sources

MIB = 1024 * 1024


def amount(done, total):
    # Keep the last fraction of a percent below 100 until the final byte.
    tenths = done * 1000 // total
    return '%5.1f%%   %7.1f / %.1f MiB' % (tenths / 10, done / MIB, total / MIB)


def rate(delta, elapsed, remaining):
    if delta <= 0 or elapsed <= 0 or remaining <= 0:
        return ''
    speed = delta / elapsed
    seconds = int(remaining / speed + 0.5)
    return '   %.2f MiB/s   ETA %d:%02d' % (speed / MIB, seconds // 60, seconds % 60)


class ReadProgress:
    """Report bytes processed during a hash pass. The verifier owns the verdict."""

    def __init__(self, label, total):
        self.label = label
        self.total = total
        self.start = self.last = None

    def __call__(self, count):
        now = time.monotonic()
        if self.start is None:
            self.start = now
        final = count == self.total
        terminal = sys.stderr.isatty()
        if not final and self.last is not None and now - self.last < (1 if terminal else 15):
            return
        self.last = now
        line = self.label + '   ' + amount(count, self.total)
        line += rate(count, now - self.start, self.total - count)
        if terminal:
            print('\r' + line.ljust(76), end='\n' if final else '', file=sys.stderr, flush=True)
        else:
            print(line, file=sys.stderr, flush=True)


def _regular_size(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid():
        return info.st_size
    return None


def _directory(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid()


def snapshot(depot, lab):
    """Read only metadata for known names. Also works with the first lab version."""
    disks = []
    if _directory(lab.parent) and _directory(lab):
        for name in ('trial.img', 'control.img'):
            disk = lab / name
            if _regular_size(disk) is not None:
                disks.append(name + (' in use' if forge.busy(disk) else ' present'))
    if not _directory(depot.parent) or not _directory(depot):
        return None, None, disks
    name = sources.ISO.filename
    cached = _regular_size(depot / name)
    if cached is not None:
        return 'CACHE', cached, disks
    partial = []
    for folder in depot.glob('tmp*'):
        if not _directory(folder):
            continue
        size = _regular_size(folder / name)
        if size is not None:
            partial.append(size)
    if len(partial) > 1:
        return 'MULTIPLE', None, disks
    if partial:
        return 'TEMP', partial[0], disks
    return None, None, disks


def describe(sample, total, previous=None, elapsed=0):
    stage, size, disks = sample
    if stage == 'MULTIPLE':
        text = 'Multiple temporary images. Check the original terminal.'
    elif size is None:
        text = 'No ISO visible yet. Check the original terminal for setup or connection errors.'
    elif size > total:
        text = 'ISO exceeds the pinned size. Check the original terminal.'
    else:
        text = stage + '   ' + amount(size, total)
        if size == total:
            text += '   Full size. Verification is separate.'
        elif stage == 'CACHE':
            text += '   Incomplete cached file.'
        elif previous is not None and previous[0] == stage:
            if previous[1] == size and elapsed >= 15:
                text += '   No growth for %ds' % int(elapsed)
            elif previous[1] < size:
                text += rate(size - previous[1], elapsed, total - size)
    if disks:
        text += '   ' + ', '.join(disks)
    return text


def show(depot, lab, watch=False):
    previous = None
    since = time.monotonic()
    while True:
        sample = snapshot(depot, lab)
        now = time.monotonic()
        line = describe(sample, sources.ISO.size, previous, now - since)
        print(time.strftime('%H:%M:%S') + '   ' + line, flush=True)
        if not watch:
            return
        if previous is None or sample[:2] != previous[:2]:
            previous, since = sample, now
        time.sleep(2)
