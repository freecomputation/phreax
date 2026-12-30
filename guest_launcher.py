#!/usr/bin/python3 -I
"""guest-launcher — coordinate private, disposable Trinity guest workers."""
import argparse
import base64
import binascii
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import shlex
import stat
import subprocess
import sys
import threading
import time

STORE = Path('/usr/share/trinity/workers')
QEMU = '/usr/bin/qemu-system-x86_64'
MEMORY = {'linux': 256, 'system-kernel': 384, 'hurd': 768}
ASSETS = {'linux': ('linux.vmlinuz', 'linux.cpio'),
          'system-kernel': ('system-kernel.vmlinuz', 'system-kernel.cpio'),
          'hurd': ('hurd.iso', 'hurd.raw')}
MAX_JOB = 96
MAX_REPLY = 256
MAX_BOOT_LOG = 131072
ENV = {'PATH': '/usr/bin:/bin', 'LC_ALL': 'C'}


class WorkerError(Exception):
    """A sanitized failure. Never include guest output or job data."""


def capacity():
    """Conservative instantaneous budget in MiB. Keep space for the desktop."""
    values = {}
    for line in Path('/proc/meminfo').read_text().splitlines():
        if line.startswith(('MemTotal:', 'MemAvailable:')):
            key, value, units = line.split()
            if units != 'kB':
                raise WorkerError('cannot measure available memory')
            values[key[:-1]] = int(value) // 1024
    if len(values) != 2:
        raise WorkerError('cannot measure available memory')
    return max(0, values['MemAvailable'] - max(768, values['MemTotal'] // 5))


def check_owner(path, uid, directory=False):
    s = path.lstat()
    is_type = stat.S_ISDIR if directory else stat.S_ISREG
    if not is_type(s.st_mode) or s.st_uid != uid or s.st_mode & 0o022:
        raise WorkerError('unsafe worker store')
    return s.st_size


def verify(kind, directory=STORE, uid=0):
    """Detect changes to the installed images. Trust comes from installation."""
    check_owner(directory, uid, directory=True)
    manifest = directory / 'manifest.json'
    if check_owner(manifest, uid) > 8192:
        raise WorkerError('bad worker manifest')
    try:
        pins = json.loads(manifest.read_bytes())
    except (ValueError, UnicodeError) as exc:
        raise WorkerError('bad worker manifest') from exc
    if not isinstance(pins, dict) or not all(name in pins for name in ASSETS[kind]):
        raise WorkerError(kind + ' worker is not installed')
    paths = [directory / name for name in ASSETS[kind]]
    for path in paths:
        size = check_owner(path, uid)
        if not 0 < size <= 512 * 1024 * 1024:
            raise WorkerError('invalid worker image size')
        sha = hashlib.sha256()
        with path.open('rb') as f:
            for block in iter(lambda: f.read(1024 * 1024), b''):
                sha.update(block)
        if pins[path.name] != {'bytes': size, 'sha256': sha.hexdigest()}:
            raise WorkerError('worker image differs from its installed manifest')
    return paths


def qemu_args(kind, paths, kvm):
    args = [QEMU, '-no-user-config', '-nodefaults', '-no-reboot', '-machine', 'pc',
            '-accel', 'kvm' if kvm else 'tcg,thread=single',
            '-cpu', 'host' if kvm else 'max', '-m', str(MEMORY[kind]), '-smp', '1',
            '-nic', 'none', '-display', 'none', '-monitor', 'none', '-serial', 'stdio',
            '-sandbox', 'on,obsolete=deny,elevateprivileges=deny,spawn=deny,resourcecontrol=deny']
    first, second = map(str, paths)
    if kind == 'hurd':
        args += ['-boot', 'd', '-vga', 'std',
                 '-drive', 'if=ide,index=2,media=cdrom,readonly=on,format=raw,file=' + first,
                 '-drive', 'if=ide,index=0,media=disk,format=raw,snapshot=on,file=' + second]
    else:
        args += ['-kernel', first, '-initrd', second, '-append',
                 'console=ttyS0,115200 rdinit=/init quiet loglevel=3 panic=-1']
    return args


def launch(kind):
    if os.geteuid() == 0:
        raise WorkerError('start guest-launcher as a regular user')
    paths = verify(kind)
    kvm = os.access('/dev/kvm', os.R_OK | os.W_OK)
    process = subprocess.Popen(qemu_args(kind, paths, kvm), env=ENV, cwd='/',
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, bufsize=0)
    return Worker(kind, process, timeout=180 if kvm else 360)


def decode(operation, raw):
    if operation == 'digest' and re.fullmatch(b'[0-9a-f]{64}', raw):
        return raw
    if operation == 'words' and re.fullmatch(b'0|[1-9][0-9]?', raw) and int(raw) <= MAX_JOB:
        return raw
    if operation == 'upper':
        try:
            value = base64.b64decode(raw, validate=True)
        except binascii.Error:
            value = b''
        if 0 < len(value) <= MAX_JOB and base64.b64encode(value) == raw:
            return value
    raise WorkerError('invalid response from worker')


class Worker:
    def __init__(self, kind, process, timeout=180):
        self.kind = kind
        self.process = process
        self.lock = threading.Lock()
        self.sequence = 0
        self.buffer = bytearray()
        try:
            ready = self._receive(b'TR1 READY ', timeout, MAX_BOOT_LOG)
            if ready != kind.encode():
                raise WorkerError('unexpected worker type')
            if self.run('digest', b'Trinity') != hashlib.sha256(b'Trinity').hexdigest().encode():
                raise WorkerError('worker self-test failed')
        except BaseException:
            self.close()
            raise

    def _receive(self, prefix, timeout, budget):
        deadline = time.monotonic() + timeout
        with selectors.DefaultSelector() as events:
            events.register(self.process.stdout, selectors.EVENT_READ)
            while True:
                while b'\n' in self.buffer:
                    line, _, self.buffer = self.buffer.partition(b'\n')
                    line = bytes(line).strip(b'\r')
                    if line.startswith(prefix):
                        if len(line) > MAX_REPLY:
                            raise WorkerError('oversized response')
                        return line[len(prefix):]
                if budget <= 0 or len(self.buffer) > 4096:
                    raise WorkerError('worker exceeded output limit')
                remaining = deadline - time.monotonic()
                if remaining <= 0 or not events.select(remaining):
                    raise WorkerError('worker timed out')
                block = os.read(self.process.stdout.fileno(), min(4096, budget))
                if not block:
                    raise WorkerError('worker stopped')
                self.buffer.extend(block)
                budget -= len(block)

    def _stop(self):
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.process.stdin.close()
        self.process.stdout.close()

    def run(self, operation, data):
        if operation not in ('words', 'digest', 'upper') or not 0 < len(data) <= MAX_JOB:
            raise WorkerError('use words, digest or upper on 1 to 96 bytes')
        with self.lock:
            if self.process.poll() is not None:
                raise WorkerError('worker stopped')
            self.sequence += 1
            if self.sequence > 999999999:
                raise WorkerError('rotate worker before another request')
            number = str(self.sequence).encode()
            request = b' '.join((b'TR1 ASK', number, operation.encode(),
                                 base64.b64encode(data))) + b'\n'
            try:
                if self.process.stdin.write(request) != len(request):
                    raise WorkerError('short worker request')
                self.process.stdin.flush()
                reply = self._receive(b'TR1 OK ' + number + b' ', 30, 4096)
                return decode(operation, reply)
            except BaseException:
                self._stop()
                raise

    def close(self):
        with self.lock:
            self._stop()


class Fleet:
    """Serialize changes to the worker set. Independent workers can run in parallel."""
    def __init__(self, start=launch, available=capacity):
        self.workers = {}
        self._start = start
        self._available = available
        self._budget = available()
        self._mutation = threading.Lock()
        self._lock = threading.Condition()
        self._active = {}

    @staticmethod
    def cost(kind):
        return MEMORY[kind] + 128

    def start(self, name, kind, replace=False):
        if not re.fullmatch('[a-z][a-z0-9-]{0,23}', name) or kind not in MEMORY:
            raise WorkerError('use a short lowercase name and linux, hurd or system-kernel')
        with self._mutation:
            old = self.workers.get(name)
            if (old is not None) != replace:
                raise WorkerError('choose a new name for start, an existing one for rotate')
            used = sum(self.cost(w.kind) for w in self.workers.values())
            if self.cost(kind) > min(self._budget - used, self._available()):
                raise WorkerError('insufficient guest memory budget, existing workers unchanged')
            new = self._start(kind)
            with self._lock:
                self.workers[name] = new
                self._lock.notify_all()
                if old:
                    self._lock.wait_for(lambda: old not in self._active)
            if old:
                old.close()

    def run(self, name, operation, data):
        with self._lock:
            worker = self.workers.get(name)
            if worker is None:
                raise WorkerError('unknown worker')
            self._active[worker] = self._active.get(worker, 0) + 1
        try:
            return worker.run(operation, data)
        finally:
            with self._lock:
                self._active[worker] -= 1
                if not self._active[worker]:
                    del self._active[worker]
                    self._lock.notify_all()

    def stop(self, name):
        with self._mutation:
            with self._lock:
                worker = self.workers.pop(name, None)
                self._lock.wait_for(lambda: worker not in self._active)
            if worker is None:
                raise WorkerError('unknown worker')
            worker.close()

    def close(self):
        for name in list(self.workers):
            self.stop(name)

    def compare(self, first, second, data):
        if first == second:
            raise WorkerError('choose independent workers')
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as jobs:
            replies = [jobs.submit(self.run, name, 'digest', data) for name in (first, second)]
            known = hashlib.sha256(data).hexdigest().encode()
            if not all(job.result() == known for job in replies):
                raise WorkerError('results disagree')
        return known

    def relay(self, first, second, data):
        transformed = self.run(first, 'upper', data)
        if transformed != data.upper():
            raise WorkerError('unexpected upstream result')
        reply = self.run(second, 'digest', transformed)
        if reply != hashlib.sha256(transformed).hexdigest().encode():
            raise WorkerError('unexpected downstream result')
        return reply


def demo(fleet, rotate=True):
    sample = b'Thy word is a lamp unto my feet'
    fleet.start('linux-worker', 'linux')
    print('GNU/Linux worker ready', flush=True)
    fleet.start('hurd-worker', 'hurd')
    print('GNU/Hurd worker ready', flush=True)
    fleet.compare('linux-worker', 'hurd-worker', sample)
    fleet.relay('linux-worker', 'hurd-worker', sample)
    fleet.relay('hurd-worker', 'linux-worker', sample)
    print('Both directions and independent computation verified', flush=True)
    if rotate:
        fleet.start('linux-worker', 'linux', replace=True)
        fleet.compare('linux-worker', 'hurd-worker', sample)
        print('Linux replacement verified with the same Hurd worker', flush=True)


def console(fleet):
    print('start NAME linux|hurd|system-kernel    rotate NAME KIND    copy NAME NEW')
    print('run NAME upper|digest|words TEXT    compare A B TEXT    relay A B TEXT')
    print('list    stop NAME    quit     (1 to 96 UTF-8 bytes per job)')
    while True:
        try:
            parts = shlex.split(input('guest-launcher> '))
            if not parts:
                continue
            cmd, *args = parts
            if cmd == 'quit':
                return
            if cmd == 'list' and not args:
                for name, worker in fleet.workers.items():
                    print(name, worker.kind, 'ready' if worker.process.poll() is None else 'stopped')
            elif cmd in ('start', 'rotate') and len(args) == 2:
                fleet.start(*args, replace=cmd == 'rotate')
            elif cmd == 'copy' and len(args) == 2 and args[0] in fleet.workers:
                fleet.start(args[1], fleet.workers[args[0]].kind)
            elif cmd == 'stop' and len(args) == 1:
                fleet.stop(args[0])
            elif cmd in ('run', 'compare', 'relay') and len(args) >= 3:
                function = {'run': fleet.run, 'compare': fleet.compare, 'relay': fleet.relay}[cmd]
                result = function(args[0], args[1], ' '.join(args[2:]).encode())
                print(ascii(result.decode('utf8', 'replace')))
            else:
                print('Invalid command')
        except EOFError:
            return
        except WorkerError as exc:
            print('CHECK', exc)
        except (OSError, ValueError):
            print('CHECK input or worker unavailable')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('status', 'demo', 'console'), default='status', nargs='?')
    args = parser.parse_args()
    if args.action == 'status':
        print('Host kernel', os.uname().release)
        print('Acceleration', 'KVM' if os.access('/dev/kvm', os.R_OK | os.W_OK) else 'software')
        print('Available guest budget', capacity(), 'MiB')
        for kind in MEMORY:
            try:
                verify(kind)
                print(kind, 'images match installed manifest')
            except (OSError, WorkerError):
                print(kind, 'absent or unverified')
        return 0
    fleet = Fleet()
    try:
        if args.action == 'console':
            console(fleet)
        else:
            demo(fleet)
    finally:
        fleet.close()
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except WorkerError as error:
        sys.exit('CHECK ' + str(error))
    except OSError:
        sys.exit('CHECK local worker files and QEMU availability')
    except KeyboardInterrupt:
        sys.exit(130)
