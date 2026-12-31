"""Build the unprivileged Trinity runtime without a desktop or system installer."""

import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import tarfile
import tempfile

from build import ROOT, output_parent
from console_core.tuning import unique


NAME = 'trinity-backend.tar.gz'
COMMANDS = ('system-coordinator', 'system-console')
MODULES = (
    'catalog.json', 'console.py', 'coordinator.py', 'decision_engine.py',
    'event_matrix.py', 'fault_tester.py', 'layout.py', 'observations.py',
    'playback.py', 'records.py', 'rehearsal.py', 'release_monitor.py',
    'security_patcher.py', 'self_repair.py', 'tuning.py', 'wires.py',
)
SESSION_FILES = ('desktop/system-console.desktop', 'desktop/system-coordinator.desktop')

PORTABLE = {
    'trinityctl': ('bin/trinityctl', '0755'),
    'trinity-coordinator.service': ('bin/trinity-coordinator.service', '0644'),
    'backend/handoff.py': ('lib/trinity/backend/handoff.py', '0644'),
    'backend/transfer.py': ('lib/trinity/backend/transfer.py', '0644'),
    'backend/lifecycle.py': ('lib/trinity/backend/lifecycle.py', '0644'),
    'backend/master_controller.py': ('lib/trinity/backend/master_controller.py', '0644'),
    'backend/measurement.py': ('lib/trinity/backend/measurement.py', '0644'),
    'backend/recovery.py': ('lib/trinity/backend/recovery.py', '0644'),
}


def portable_plan(lock):
    if (not isinstance(lock, dict) or lock.get('format') != 1
            or not isinstance(lock.get('files'), list)):
        raise ValueError('unexpected portable manifest')
    expected = PORTABLE.copy()
    result = []
    for row in lock['files']:
        source = row['source']
        if source not in expected:
            raise ValueError('unexpected or duplicate portable source')
        path, mode = expected.pop(source)
        if row['path'] != path or row['mode'] != mode:
            raise ValueError('unexpected portable destination or mode')
        result.append((source, path, int(mode, 8), row['sha256']))
    if expected:
        raise ValueError('missing portable input')
    return sorted(result)


def plan(lock):
    """Select only fixed backend paths. Never copy directories from a checkout."""
    if (not isinstance(lock, dict) or lock.get('format') != 1
            or lock.get('package') != 'trinity-workstation'
            or not isinstance(lock.get('files'), list)):
        raise ValueError('unexpected workstation manifest')
    expected = {name: ('bin/' + name, '0755') for name in COMMANDS}
    for name in MODULES:
        expected['console_core/' + name] = ('lib/trinity/system-console/' + name, '0644')
    result = []
    seen = set()
    for row in lock['files']:
        source = row['source']
        if source in seen:
            raise ValueError('duplicate source')
        seen.add(source)
        if source in SESSION_FILES:
            continue
        if source not in expected:
            raise ValueError('unexpected backend source')
        path, mode = expected[source]
        if row['path'] != 'usr/' + path or row['mode'] != mode:
            raise ValueError('unexpected backend destination or mode')
        result.append((source, path, int(mode, 8), row['sha256']))
    if len(result) != len(expected):
        raise ValueError('missing backend input')
    return sorted(result)


def inputs(root):
    for name, select in (('workstation.lock', plan), ('backend.lock', portable_plan)):
        manifest = root / name
        if manifest.is_symlink() or not manifest.is_file():
            raise ValueError('missing or linked backend manifest')
        lock = json.loads(manifest.read_text('utf-8'), object_pairs_hook=unique)
        for source, path, mode, expected in select(lock):
            item = root / source
            if item.is_symlink() or item.parent.is_symlink() or not item.is_file():
                raise ValueError('missing or linked backend input')
            data = item.read_bytes()
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError('backend input differs from manifest')
            yield path, mode, data
    license_file = root / 'LICENSE'
    if license_file.is_symlink() or not license_file.is_file():
        raise ValueError('missing or linked license')
    yield 'LICENSE', 0o644, license_file.read_bytes()


def write_archive(stream, root):
    with gzip.GzipFile(filename='', mode='wb', fileobj=stream, mtime=0) as compressed:
        with tarfile.open(fileobj=compressed, mode='w|', format=tarfile.USTAR_FORMAT) as archive:
            for path, mode, data in inputs(root):
                info = tarfile.TarInfo('trinity-backend/' + path)
                info.mode = mode
                info.size = len(data)
                archive.addfile(info, io.BytesIO(data))


def build(out, root=ROOT):
    with output_parent(out):
        with tempfile.TemporaryDirectory(dir=out) as work:
            archive = Path(work) / NAME
            with archive.open('wb') as stream:
                write_archive(stream, root)
            os.replace(archive, out / NAME)
    return out / NAME


if __name__ == '__main__':
    try:
        package = build(ROOT / 'build')
    except (OSError, KeyError, TypeError, ValueError, tarfile.TarError) as error:
        raise SystemExit('Backend build failed: ' + str(error))
    print(hashlib.sha256(package.read_bytes()).hexdigest(), package.relative_to(ROOT))
