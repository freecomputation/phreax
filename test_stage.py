import errno
import io
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest import mock
import build
import stage


class Staging(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)
        self.parent = self.work / 'build'
        self.dest = self.parent / 'stage'
        self.sentinel = self.work / 'sentinel'
        self.sentinel.write_bytes(b'unchanged')

    def test_repeat_and_independent_manifest(self):
        stage.stage(self.parent)
        path = self.dest / 'manifest.json'
        before = (self.dest.stat().st_ino, path.stat().st_ino, path.stat().st_mtime_ns,
                  path.read_bytes())
        stage.stage(self.parent)
        self.assertEqual(before, (self.dest.stat().st_ino, path.stat().st_ino,
                                  path.stat().st_mtime_ns, path.read_bytes()))
        independent = self.work / 'independent'
        stage.stage(independent)
        self.assertEqual(path.read_bytes(), (independent / 'stage/manifest.json').read_bytes())

    def test_tampering_even_with_matching_manifest(self):
        stage.stage(self.parent)
        payload = self.dest / 'root/usr/bin/trinityctl'
        metadata = self.dest / 'manifest.json'
        original = payload.read_bytes()
        tampered = b'X' + original[1:]
        payload.write_bytes(tampered)
        with self.assertRaises(ValueError):
            stage.stage(self.parent)
        files = {name: (self.dest / 'root' / name).read_bytes() for name in stage.FILES}
        forged = stage.manifest(files)
        metadata.write_bytes(forged)
        with self.assertRaises(ValueError):
            stage.stage(self.parent)
        self.assertEqual(metadata.read_bytes(), forged)
        self.assertEqual(payload.read_bytes(), tampered)

    def test_unexpected_file_in_otherwise_valid_stage(self):
        stage.stage(self.parent)
        extra = self.dest / 'root/private'
        extra.write_bytes(b'personal')
        with self.assertRaises(ValueError):
            stage.stage(self.parent)
        self.assertEqual(extra.read_bytes(), b'personal')

    def test_make_rejects_symlink_parent(self):
        checkout = self.work / 'checkout'
        checkout.mkdir()
        for name in ('Makefile', 'build.py', 'stage.py', '99trinity', 'trinityctl', 'LICENSE'):
            shutil.copy2(build.ROOT / name, checkout)
        outside = self.work / 'outside'
        outside.mkdir()
        (outside / 'sentinel').write_bytes(b'unchanged')
        (checkout / 'build').symlink_to(outside, target_is_directory=True)
        # Run the real recipes without recursively running this suite.
        for target in ('stage', 'package'):
            with self.subTest(target=target):
                result = subprocess.run(['make', '-o', 'check', target], cwd=checkout, timeout=15,
                                        capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(sorted(p.name for p in outside.iterdir()), ['sentinel'])
                self.assertEqual((outside / 'sentinel').read_bytes(), b'unchanged')

    def test_existing_destinations_preserved(self):
        for kind in ('empty', 'file', 'link', 'dangling', 'fifo', 'inaccessible'):
            with self.subTest(kind=kind):
                parent = self.work / kind
                parent.mkdir()
                dest = parent / 'stage'
                if kind in ('empty', 'inaccessible'):
                    dest.mkdir(mode=0o700)
                    if kind == 'inaccessible':
                        dest.chmod(0o000)
                        self.addCleanup(dest.chmod, 0o700)
                elif kind == 'file':
                    dest.write_bytes(b'unrelated')
                elif kind in ('link', 'dangling'):
                    dest.symlink_to(self.sentinel if kind == 'link' else self.work / 'missing')
                else:
                    os.mkfifo(dest)
                before = dest.lstat()
                with self.assertRaises((ValueError, OSError)):
                    stage.stage(parent)
                self.assertEqual(dest.lstat().st_ino, before.st_ino)
                self.assertEqual(dest.lstat().st_mode, before.st_mode)
                self.assertEqual(self.sentinel.read_bytes(), b'unchanged')

    def test_unsafe_payload_entries_preserved(self):
        for kind in ('fifo', 'hardlink', 'symlink', 'socket', 'mode'):
            with self.subTest(kind=kind):
                parent = self.work / kind
                stage.stage(parent)
                payload = parent / 'stage/root/usr/bin/trinityctl'
                if kind == 'mode':
                    payload.chmod(0o777)
                else:
                    payload.unlink()
                    if kind == 'fifo':
                        os.mkfifo(payload, 0o755)
                        payload.chmod(0o755)
                    elif kind == 'hardlink':
                        os.link(self.sentinel, payload)
                        payload.chmod(0o755)
                    elif kind == 'symlink':
                        payload.symlink_to(self.sentinel)
                    else:
                        with socket.socket(socket.AF_UNIX) as sock:
                            sock.bind(str(payload))
                before = payload.lstat()
                result = self.run_child("stage.stage(parent)", parent)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(payload.lstat().st_ino, before.st_ino)
                self.assertEqual(self.sentinel.read_bytes(), b'unchanged')

    def test_reject_bad_archive_entries(self):
        package = build.build(self.work)
        real = subprocess.check_output(['/usr/bin/dpkg-deb', '--fsys-tarfile', str(package)])
        with tarfile.open(fileobj=io.BytesIO(real)) as src:
            members = [(x, src.extractfile(x).read() if x.isfile() else None) for x in src]
        path = 'usr/bin/trinityctl'
        for label, name, kind, mode, uid, gid in [
            ('parent', '../sentinel', tarfile.REGTYPE, 0o755, 0, 0),
            ('absolute', str(self.sentinel), tarfile.REGTYPE, 0o755, 0, 0),
            ('duplicate', './' + path, tarfile.REGTYPE, 0o755, 0, 0),
            ('extra', 'personal', tarfile.REGTYPE, 0o644, 0, 0),
            ('traversal', 'usr/bin/../bin/trinityctl', tarfile.REGTYPE, 0o755, 0, 0),
            ('symlink', path, tarfile.SYMTYPE, 0o755, 0, 0),
            ('hardlink', path, tarfile.LNKTYPE, 0o755, 0, 0),
            ('device', path, tarfile.CHRTYPE, 0o755, 0, 0),
            ('block', path, tarfile.BLKTYPE, 0o755, 0, 0),
            ('fifo', path, tarfile.FIFOTYPE, 0o755, 0, 0),
            ('unknown', path, b'Z', 0o755, 0, 0),
            ('setid', path, tarfile.REGTYPE, 0o4755, 0, 0),
            ('writable', path, tarfile.REGTYPE, 0o777, 0, 0),
            ('uid', path, tarfile.REGTYPE, 0o755, 1, 0),
            ('gid', path, tarfile.REGTYPE, 0o755, 0, 1),
            ('missing', path, None, 0o755, 0, 0),
        ]:
            with self.subTest(label=label):
                buf = io.BytesIO()
                with tarfile.open(fileobj=buf, mode='w') as out:
                    for info, content in members:
                        if name == path and info.name in (path, './' + path):
                            continue
                        out.addfile(info, io.BytesIO(content) if content is not None else None)
                    if kind is not None:
                        bad = tarfile.TarInfo(name)
                        bad.type, bad.mode, bad.uid, bad.gid = kind, mode, uid, gid
                        bad.linkname = str(self.sentinel) if kind in (tarfile.SYMTYPE, tarfile.LNKTYPE) else ''
                        out.addfile(bad)
                with self.assertRaises(ValueError):
                    stage.read_archive(buf.getvalue())
        with self.assertRaises((ValueError, tarfile.TarError)):
            stage.read_archive(real.rstrip(b'\0'))
        self.assertEqual(self.sentinel.read_bytes(), b'unchanged')

    def test_invalid_package_inputs(self):
        with self.assertRaises(ValueError):
            stage.read_package(self.work / 'unexpected.deb')
        path = self.work / build.NAME
        with self.assertRaises(FileNotFoundError):
            stage.read_package(path)
        with path.open('wb') as stream:
            stream.truncate(stage.LIMIT + 1)
        with self.assertRaises(ValueError):
            stage.read_package(path)
        with mock.patch('stage.os.geteuid', return_value=0):
            with self.assertRaises(ValueError):
                stage.stage(self.parent)
        self.assertFalse(self.parent.exists())

    def test_decompressed_limit(self):
        path = self.work / build.NAME
        path.touch()
        proc = mock.MagicMock(stdout=io.BytesIO(b'0' * 65))
        proc.__enter__.return_value = proc
        with mock.patch.object(stage, 'LIMIT', 64), mock.patch.object(stage.subprocess, 'Popen', return_value=proc):
            with self.assertRaisesRegex(ValueError, 'size limit'):
                stage.read_package(path)
        proc.kill.assert_called_once()

    def test_failures_preserve_last_good_stage(self):
        stage.stage(self.parent)
        manifest = self.dest / 'manifest.json'
        before = (manifest.stat().st_ino, manifest.read_bytes())
        for name, failure in [('write_candidate', OSError(errno.ENOSPC, 'write')),
                              ('read_archive', ValueError('validation')),
                              ('publish', OSError(errno.ENOSYS, 'rename'))]:
            with self.subTest(step=name), mock.patch.object(stage, name, side_effect=failure):
                with self.assertRaises(type(failure)):
                    stage.stage(self.parent)
                self.assertEqual((manifest.stat().st_ino, manifest.read_bytes()), before)
                self.assertEqual(list(self.parent.iterdir()), [self.dest])

    def test_manifest_close_failure(self):
        stage.stage(self.parent)
        target = self.dest / 'manifest.json'
        before = target.read_bytes()
        real_open = Path.open

        def fail_close(path, *args, **kwargs):
            stream = real_open(path, *args, **kwargs)
            if path.name == 'manifest.json' and args == ('wb',):
                wrapper = mock.MagicMock()
                wrapper.__enter__.return_value = stream

                def close(*unused):
                    stream.close()
                    raise OSError(errno.EIO, 'close')

                wrapper.__exit__.side_effect = close
                return wrapper
            return stream

        with mock.patch.object(Path, 'open', fail_close):
            with self.assertRaises(OSError):
                stage.stage(self.parent)
        self.assertEqual(target.read_bytes(), before)
        self.assertEqual(list(self.parent.iterdir()), [self.dest])

    def run_child(self, code, parent):
        return subprocess.run(self.child_args(code, parent), cwd=build.ROOT, timeout=15,
                              capture_output=True)

    def child_args(self, code, parent):
        preamble = 'import os, sys, stage; from pathlib import Path; parent = Path(sys.argv[1]); '
        return [sys.executable, '-B', '-c', preamble + code, str(parent)]

    def test_interruption_before_and_after_rename(self):
        code = """
real = stage.publish
def exit_at_publish(work, parent_fd):
    if AFTER:
        real(work, parent_fd)
    os._exit(91)
stage.publish = exit_at_publish
stage.stage(parent)
"""
        for after in (False, True):
            with self.subTest(after=after):
                parent = self.work / str(after)
                result = self.run_child(code.replace('AFTER', repr(after)), parent)
                self.assertEqual(result.returncode, 91, result.stderr)
                self.assertEqual((parent / 'stage/manifest.json').is_file(), after)
                scratch = set(parent.glob('.stage-*'))
                self.assertEqual(len(scratch), 1)
                stage.stage(parent)
                self.assertTrue((parent / 'stage/root/usr/bin/trinityctl').is_file())
                self.assertEqual(set(parent.glob('.stage-*')), scratch)

    def test_concurrent_publishers(self):
        code = r"""
from time import monotonic, sleep
from unittest.mock import patch
real_publish = stage.publish
real_read = stage.read_package
def inputs(path):
    files = real_read(path)
    if DIFFERENT:
        files['usr/bin/trinityctl'] += b'\n# alternate\n'
    return files
def publish_together(work, parent_fd):
    (parent / MARKER).touch()
    deadline = monotonic() + 8
    while not (parent / OTHER).exists():
        if monotonic() > deadline:
            raise SystemExit(3)
        sleep(0.01)
    real_publish(work, parent_fd)
with patch.object(stage, 'read_package', inputs), patch.object(stage, 'publish', publish_together):
    try:
        stage.stage(parent)
    except ValueError:
        raise SystemExit(2)
"""
        for different in (False, True):
            with self.subTest(different=different):
                parent = self.work / str(different)
                procs = []
                try:
                    for i in range(2):
                        script = code.replace('DIFFERENT', repr(different and i == 1))
                        script = script.replace('MARKER', repr('ready' + str(i)))
                        script = script.replace('OTHER', repr('ready' + str(1 - i)))
                        procs.append(subprocess.Popen(self.child_args(script, parent), cwd=build.ROOT,
                                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE))
                    results = [proc.communicate(timeout=15) for proc in procs]
                    self.assertEqual(sorted(proc.returncode for proc in procs),
                                     [0, 2 if different else 0], results)
                finally:
                    for proc in procs:
                        if proc.poll() is None:
                            proc.kill()
                        proc.communicate()
                root = parent / 'stage/root'
                original = (build.ROOT / 'trinityctl').read_bytes()
                expected = original + b'\n# alternate\n' if procs[0].returncode == 2 else original
                self.assertEqual((root / 'usr/bin/trinityctl').read_bytes(), expected)
                self.assertEqual((parent / 'stage/manifest.json').read_bytes(),
                                 stage.manifest({name: (root / name).read_bytes() for name in stage.FILES}))


if __name__ == '__main__':
    unittest.main()
