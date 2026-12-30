"""Validate and publish the local profile package without extracting archive paths."""
from contextlib import contextmanager
import ctypes
import errno
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tarfile
import tempfile
import build

FILES = {build.CONF: 0o644, 'usr/bin/trinityctl': 0o755,
         'usr/share/doc/trinity-profile/copyright': 0o644}
DIRS = {str(parent) for name in FILES for parent in Path(name).parents if str(parent) != '.'}
LIMIT = 8 * 1024 * 1024


def require_developer():
    if os.geteuid() == 0:
        raise ValueError('staging requires an ordinary user')


def read_package(package):
    require_developer()
    if package.name != build.NAME:
        raise ValueError('unexpected package name')
    info = package.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > LIMIT:
        raise ValueError('invalid package')
    with subprocess.Popen(['/usr/bin/dpkg-deb', '--fsys-tarfile', str(package)],
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
        try:
            data = proc.stdout.read(LIMIT + 1)
        except BaseException:
            proc.kill()
            raise
        if len(data) > LIMIT:
            proc.kill()
            raise ValueError('package archive exceeds size limit')
        if proc.wait():
            raise ValueError('invalid package archive')
    return read_archive(data)


def read_archive(data):
    if len(data) > LIMIT:
        raise ValueError('package archive exceeds size limit')
    result, seen = {}, set()
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:') as archive:
        for member in archive:
            name = member.name
            if name.startswith('./'):
                name = name[2:]
            if name == '.' and member.isdir():
                name = ''
            parts = name.split('/') if name else []
            if name in seen or any(part in ('', '.', '..') for part in parts):
                raise ValueError('invalid or duplicate archive path')
            if member.uid != 0 or member.gid != 0:
                raise ValueError('invalid archive ownership')
            if member.pax_headers or not 0 <= member.size <= LIMIT:
                raise ValueError('unsupported archive metadata')
            seen.add(name)
            if member.isdir() and (not name or name in DIRS):
                if member.mode != 0o755 or member.size != 0:
                    raise ValueError('invalid archive directory')
                continue
            if (member.type not in (tarfile.REGTYPE, tarfile.AREGTYPE)
                    or name not in FILES or member.mode != FILES[name]):
                raise ValueError('invalid archive member')
            with archive.extractfile(member) as source:
                content = source.read(member.size + 1)
            if len(content) != member.size:
                raise ValueError('short archive member')
            result[name] = content
        # tarfile may stop at an invalid header. Require actual zero padding.
        if len(data) - archive.offset < 1024 or any(data[archive.offset:]):
            raise ValueError('invalid archive terminator')
    if set(result) != set(FILES) or not DIRS.issubset(seen):
        raise ValueError('missing archive member')
    return result


def manifest(files):
    return (json.dumps({'version': 1, 'files': [
        {'path': name, 'sha256': hashlib.sha256(files[name]).hexdigest(),
         'size': len(files[name]), 'mode': format(FILES[name], '04o')}
        for name in sorted(files)]}, sort_keys=True, indent=2) + '\n').encode()


@contextmanager
def open_entry(name, flags, parent=None):
    fd = os.open(name, flags, dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)


def check_entry(info, directory, mode):
    if info.st_uid != os.geteuid() or stat.S_IMODE(info.st_mode) != mode:
        raise ValueError('stage ownership or mode differs')
    if directory:
        if not stat.S_ISDIR(info.st_mode):
            raise ValueError('stage directory differs')
    elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError('stage file type or link count differs')


def compare(fd, files):
    expected = {'root/' + name: (FILES[name], data) for name, data in files.items()}
    expected['manifest.json'] = (0o644, manifest(files))
    dirs = {'root'} | {'root/' + name for name in DIRS}
    paths = set(expected) | dirs

    def walk(parent, prefix=''):
        want = {p[len(prefix):].split('/')[0] for p in paths if p.startswith(prefix)}
        with os.scandir(parent) as entries:
            for entry in entries:
                if entry.name not in want:
                    raise ValueError('unexpected stage entry')
                want.remove(entry.name)
                path = prefix + entry.name
                directory = path in dirs
                mode = 0o755 if directory else expected[path][0]
                before = entry.stat(follow_symlinks=False)
                check_entry(before, directory, mode)
                flags = build.DIR_FLAGS if directory else os.O_NOFOLLOW | os.O_NONBLOCK
                with open_entry(entry.name, flags, parent) as child:
                    after = os.fstat(child)
                    check_entry(after, directory, mode)
                    if (after.st_dev, after.st_ino) != (before.st_dev, before.st_ino):
                        raise ValueError('stage entry changed during inspection')
                    if directory:
                        walk(child, path + '/')
                    else:
                        data = expected[path][1]
                        with os.fdopen(child, 'rb', closefd=False) as source:
                            if after.st_size != len(data) or source.read(len(data) + 1) != data:
                                raise ValueError('stage file contents differ')
        if want:
            raise ValueError('missing stage entry')

    check_entry(os.fstat(fd), True, 0o700)
    walk(fd)


def write_candidate(candidate, files):
    candidate.mkdir(mode=0o700)
    candidate.chmod(0o700)
    root = candidate / 'root'
    for path in [root, *(root / name for name in sorted(DIRS))]:
        path.mkdir(mode=0o700)
        path.chmod(0o755)
    for name, data in files.items():
        path = root / name
        path.write_bytes(data)
        path.chmod(FILES[name])
    path = candidate / 'manifest.json'
    with path.open('wb') as output:
        output.write(manifest(files))
    path.chmod(0o644)


def publish(work_fd, parent_fd):
    try:
        rename = ctypes.CDLL(None, use_errno=True).renameat2
    except AttributeError:
        raise ValueError('renameat2 is unavailable') from None
    rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    rename.restype = ctypes.c_int
    if rename(work_fd, b'candidate', parent_fd, b'stage', 1):
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err))


def stage(parent):
    require_developer()
    with build.output_parent(parent) as parent_fd:
        tmp = tempfile.TemporaryDirectory(dir=parent, prefix='.stage-')
        try:
            work = Path(tmp.name)
            files = read_package(build.build(work))
            candidate = work / 'candidate'
            write_candidate(candidate, files)
            with open_entry(candidate, build.DIR_FLAGS) as candidate_fd:
                compare(candidate_fd, files)
            with open_entry(work, build.DIR_FLAGS) as work_fd:
                try:
                    publish(work_fd, parent_fd)
                except FileExistsError:
                    with open_entry('stage', build.DIR_FLAGS, parent_fd) as existing:
                        compare(existing, files)
        finally:
            try:
                tmp.cleanup()
            except OSError:
                print('Could not remove private staging workspace', file=sys.stderr)


if __name__ == '__main__':
    try:
        stage(build.ROOT / 'build')
    except (ValueError, tarfile.TarError, OSError, subprocess.SubprocessError) as error:
        detail = str(error) if type(error) is ValueError else 'could not validate or publish the candidate'
        raise SystemExit('Stage failed: ' + detail) from None
    print('Stage ready: build/stage')
