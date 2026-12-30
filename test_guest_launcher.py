"""Local protocol and lifecycle tests. No boot, downloads or root access."""
import base64
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import threading
import unittest

import guest_launcher as c


class Stub:
    def __init__(self, kind):
        self.kind = kind
        self.closed = False

    def run(self, operation, data):
        if self.closed:
            raise AssertionError('routed to a retired worker')
        if operation == 'upper':
            return data.upper()
        return hashlib.sha256(data).hexdigest().encode()

    def close(self):
        self.closed = True


class Routing(unittest.TestCase):
    def setUp(self):
        self.fleet = c.Fleet(Stub, lambda: 4096)
        self.addCleanup(self.fleet.close)

    def test_independent_workers(self):
        for kind in ('linux', 'hurd', 'system-kernel'):
            self.fleet.start(kind, kind)
        self.fleet.start('second', 'system-kernel')
        self.assertIsNot(self.fleet.workers['system-kernel'], self.fleet.workers['second'])
        with self.assertRaises(c.WorkerError):
            self.fleet.start('linux', 'hurd')
        self.assertEqual(self.fleet.compare('linux', 'hurd', b'40'),
                         hashlib.sha256(b'40').hexdigest().encode())
        self.assertEqual(self.fleet.relay('system-kernel', 'hurd', b'light'),
                         hashlib.sha256(b'LIGHT').hexdigest().encode())
        self.fleet.workers['hurd'].run = lambda op, data: b'wrong'
        with self.assertRaises(c.WorkerError):
            self.fleet.compare('linux', 'hurd', b'40')
        with self.assertRaises(c.WorkerError):
            self.fleet.relay('hurd', 'linux', b'light')

    def test_failed_replacement_preserves_old_worker(self):
        self.fleet.start('linux-worker', 'linux')
        old = self.fleet.workers['linux-worker']

        def broken(kind):
            raise c.WorkerError('failed boot')
        self.fleet._start = broken
        with self.assertRaises(c.WorkerError):
            self.fleet.start('linux-worker', 'hurd', replace=True)
        self.assertIs(old, self.fleet.workers['linux-worker'])
        self.assertFalse(old.closed)

    def test_rotation_drains_old_jobs_and_routes_new_ones(self):
        self.fleet.start('linux-worker', 'linux')
        old = self.fleet.workers['linux-worker']
        started, release = threading.Event(), threading.Event()

        def long_job(op, data):
            started.set()
            if not release.wait(10):
                raise AssertionError('rotation stalled')
            self.assertFalse(old.closed)
            return data
        old.run = long_job
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as jobs:
            pending = jobs.submit(self.fleet.run, 'linux-worker', 'upper', b'A')
            self.assertTrue(started.wait(5))
            try:
                replacement = jobs.submit(self.fleet.start, 'linux-worker', 'hurd', True)
                with self.fleet._lock:
                    self.assertTrue(self.fleet._lock.wait_for(
                        lambda: self.fleet.workers['linux-worker'] is not old, 5))
                self.assertFalse(old.closed)
                self.assertEqual(self.fleet.run('linux-worker', 'upper', b'next'), b'NEXT')
            finally:
                release.set()
            self.assertEqual(pending.result(), b'A')
            replacement.result()
        self.assertTrue(old.closed)

    def test_memory_budget_includes_temporary_overlap(self):
        fleet = c.Fleet(Stub, lambda: 512)
        self.addCleanup(fleet.close)
        fleet.start('a', 'linux')
        with self.assertRaises(c.WorkerError):
            fleet.start('a', 'linux', replace=True)
        with self.assertRaises(c.WorkerError):
            fleet.start('b', 'system-kernel')
        self.assertFalse(fleet.workers['a'].closed)
        fleet.stop('a')
        fleet.start('b', 'system-kernel')

    def test_no_command_or_path_as_guest_name(self):
        for name in ('', '../rooks', 'x,y', 'x y', '-drive', 'x' * 25, 'A'):
            with self.assertRaises(c.WorkerError):
                self.fleet.start(name, 'linux')
        with self.assertRaises(c.WorkerError):
            self.fleet.start('linux-worker', '/tmp/linux')
        with self.assertRaises(c.WorkerError):
            self.fleet.run('absent', 'words', b'x')

    def test_isolation_options(self):
        for kind in c.MEMORY:
            for kvm in (False, True):
                args = c.qemu_args(kind, c.ASSETS[kind], kvm)
                self.assertEqual(args[args.index('-nic') + 1], 'none')
                self.assertEqual(args[args.index('-monitor') + 1], 'none')
                self.assertIn('spawn=deny', args[args.index('-sandbox') + 1])
                self.assertIn('-nodefaults', args)
                self.assertFalse(set(args) & {'-virtfs', '-fsdev', '-qmp', '-vnc', '-net'})
                for i, arg in enumerate(args):
                    if arg == '-drive':
                        self.assertIn('format=raw', args[i+1])
                        self.assertRegex(args[i+1], '(readonly|snapshot)=on')


class Protocol(unittest.TestCase):
    def test_real_worker_handles_only_data(self):
        proc = sp.Popen(['/bin/bash', 'image_builder/guest/worker.sh', 'linux'], env=c.ENV,
                        stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.PIPE)
        self.addCleanup(proc.stderr.close)
        worker = c.Worker('linux', proc, timeout=5)
        self.addCleanup(worker.close)
        for sample in (b'$(exit 9)', b'recovery-manager\nTR1 READY hurd', b'\x00' * 96):
            self.assertEqual(worker.run('digest', sample), hashlib.sha256(sample).hexdigest().encode())
            self.assertEqual(worker.run('upper', sample), sample.upper())
            self.assertEqual(worker.run('words', sample), str(len(sample.split())).encode())
        self.assertEqual(worker.run('words', b'Many   hands\none task'), b'4')
        for op, data in (('exec', b'no'), ('words', b''), ('upper', b'x' * 97)):
            with self.assertRaises(c.WorkerError):
                worker.run(op, data)

    def test_malformed_responses(self):
        for op, answer in (('words', b'01'), ('words', b'97'), ('words', b'1\x1b'),
                           ('digest', b'f' * 63), ('digest', b'g' * 64),
                           ('upper', b'?'), ('upper', base64.b64encode(b'z' * 97))):
            with self.assertRaises(c.WorkerError):
                c.decode(op, answer)

    def test_failed_boot_reaps_child(self):
        for program in ("print('TR1 READY hurd')", "print('x' * 20000)",
                        "import time; time.sleep(5)"):
            proc = sp.Popen([sys.executable, '-I', '-u', '-c', program], stdin=sp.PIPE,
                            stdout=sp.PIPE, stderr=sp.DEVNULL)
            with self.assertRaises(c.WorkerError):
                c.Worker('linux', proc, timeout=0.35)
            self.assertIsNotNone(proc.poll())

    def test_corrupt_and_substituted_images(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            checks = {}
            for name in c.ASSETS['linux']:
                (folder / name).write_bytes(b'x')
                checks[name] = {'bytes': 1, 'sha256': hashlib.sha256(b'x').hexdigest()}
            (folder / 'manifest.json').write_text(json.dumps(checks))
            for path in folder.iterdir():
                path.chmod(0o644)
            c.verify('linux', folder, os.getuid())
            image = folder / 'linux.cpio'
            image.chmod(0o664)
            with self.assertRaises(c.WorkerError):
                c.verify('linux', folder, os.getuid())
            image.chmod(0o644)
            image.write_bytes(b'y')
            with self.assertRaises(c.WorkerError):
                c.verify('linux', folder, os.getuid())
            image.unlink()
            image.symlink_to('linux.vmlinuz')
            with self.assertRaises(c.WorkerError):
                c.verify('linux', folder, os.getuid())


if __name__ == '__main__':
    unittest.main()
