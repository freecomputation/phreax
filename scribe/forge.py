"""Run the two offline P3 preparation jobs. No disk on the host is a target."""
import argparse
import fcntl
import hashlib
import os
from pathlib import Path
import re
import shutil
import stat
import struct
import subprocess as sp
import sys
import tempfile
import time

from build import output_parent
from . import sources, workers

ROOT = sources.ROOT
BUILD = ROOT / 'build'
DEPOT = BUILD / 'depot'
VM = BUILD / 'lab' / 'vm'
JOBS = {'live': ('Desktop', 48, 1536, 1), 'king': ('K0 control', 128, 1792, 2)}
LOCAL_QEMU = ('qemu-system-x86 qemu-system-common qemu-system-data seabios '
              'libdaxctl1 libfdt1 libndctl6 libpmem1 librdmacm1t64 libslirp0 '
              'liburing2 libusbredirparser1t64').split()
BUSYBOX = sources.Input('busybox', 2124608,
                        '1333524a67073b35f66e6d68bca393f2cd5872ab727dbe1e780282157e6f8032')


def regular(path):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or info.st_uid != os.getuid() or info.st_mode & 0o002):
        raise ValueError('unsafe workspace file')
    return info


def busy(disk):
    """Look for a conflicting QEMU lock without taking or changing any lock."""
    with disk.open('rb') as f:
        # Linux amd64 struct flock. Query a write lock across the whole disk.
        request = struct.pack('hhqqi4x', fcntl.F_WRLCK, os.SEEK_SET, 0, 0, 0)
        result = fcntl.fcntl(f, fcntl.F_GETLK, request)
        return struct.unpack_from('h', result)[0] != fcntl.F_UNLCK


def identity(job, info):
    scope = 'kernel' if job == 'king' else 'live'
    pins = [sources.ISO, *sources.packages(scope).values()]
    if job == 'king':
        pins.extend(sources.SOURCES)
    digest = hashlib.sha256(''.join(pin.sha256 for pin in pins).encode()).hexdigest()
    return f'1 {job} {info.st_dev} {info.st_ino} {info.st_size} {digest}\n'


def state(job):
    disk = VM / (job + '.img')
    try:
        info = regular(disk)
    except FileNotFoundError:
        return 'new', ''
    if info.st_size != JOBS[job][1] << 30:
        raise ValueError('wrong workspace size')
    stamp = disk.with_suffix('.job')
    if regular(stamp).st_size > 256 or stamp.read_text() != identity(job, info):
        raise ValueError('workspace or package set changed')
    running = busy(disk)
    serial = disk.with_suffix('.serial')
    try:
        regular(serial)
        with serial.open('rb') as f:
            f.seek(max(0, os.fstat(f.fileno()).st_size - 8192))
            lines = f.read().splitlines()
    except FileNotFoundError:
        lines = []
    if running:
        steps = [row.split()[0] for row in lines
                 if re.match(rb'^[0-9]{1,8} +(?:Unpacking |Setting up |[A-Z]+  )', row)]
        return 'running', (' · progress mark ' + steps[-1].decode()) if steps else ''
    # Kernel poweroff diagnostics may follow PID 1's last line.
    exits = [row for row in lines if row.startswith(b'Trinity guest exit ')]
    if exits == [b'Trinity guest exit 0'] and b'Trinity guest complete' in lines:
        return 'complete', ''
    if exits:
        return 'failed', ' · review the private serial log'
    return 'interrupted', ' · run again to continue'


def status(job):
    phase, detail = state(job)
    print(f'{JOBS[job][0]}  {phase}{detail}', flush=True)
    return phase


def command(args, **kwargs):
    return sp.run(args, check=True, env=sources.ENV, **kwargs)


def seed(job, folder, tools):
    root = folder / 'seed'
    pkgs = root / 'pkgs'
    pkgs.mkdir(parents=True)
    root.chmod(0o755)
    pkgs.chmod(0o755)
    for binary in ('unsquashfs', 'mksquashfs'):
        workers.copy(tools / 'usr/bin' / binary, root / binary, 0o755)
    scope = 'kernel' if job == 'king' else 'live'
    if job == 'king':
        workers.copy(ROOT / 'kernel/control.sh', root / 'task.sh')
        workers.copy(ROOT / 'kernel/build-kernel.sh', root / 'build-kernel.sh')
    else:
        workers.copy(workers.GUEST / 'prepare.sh', root / 'task.sh')
    with (root / (scope + '.sha256')).open('x') as manifest:
        for spec, pin in sorted(sources.packages(scope).items()):
            if job == 'king' and spec.partition('=')[0] in sources.BOOTSTRAP:
                continue
            os.link(DEPOT / pin.filename, pkgs / pin.filename)
            print(pin.sha256, ' pkgs/' + pin.filename, file=manifest)
        if job == 'king':
            for pin in sources.SOURCES:
                workers.copy(DEPOT / pin.filename, root / pin.filename)
                print(pin.sha256, ' ' + pin.filename, file=manifest)
    size = sum(p.stat().st_size for p in root.rglob('*') if p.is_file())
    with (folder / 'medium').open('xb') as f:
        f.truncate(size + size // 5 + (64 << 20))
    command(['mkfs.ext4', '-q', '-m', '0', '-L', 'INPUTS', '-d', 'seed', 'medium'], cwd=folder)


def bootstrap(folder):
    """Use the verified ISO and Ecne binaries without installing host packages."""
    tools = folder / 'tools'
    qemu = Path('/usr/bin/qemu-system-x86_64')
    local = not qemu.is_file()
    needed = set(sources.BOOTSTRAP)
    if local:
        needed.update(LOCAL_QEMU)
    for spec, pin in sources.packages('live').items():
        if spec.partition('=')[0] in needed:
            command(['dpkg-deb', '-x', pin.verify(DEPOT), tools])
    command(['xorriso', '-report_about', 'WARNING', '-osirrox', 'on', '-indev',
             DEPOT / sources.ISO.filename, '-extract', '/casper/filesystem.squashfs',
             'squash'], cwd=folder)
    root = folder / 'initramfs'
    for name in ('bin', 'dev', 'proc', 'sys'):
        (root / name).mkdir(parents=True)
    with (root / 'bin/busybox').open('xb') as f:
        command([tools / 'usr/bin/unsquashfs', '-processors', '1', '-cat',
                 'squash', 'usr/bin/busybox'], cwd=folder, stdout=f)
    BUSYBOX.verify(root / 'bin').chmod(0o755)
    workers.copy(workers.GUEST / 'init', root / 'init', 0o755)
    workers.initramfs(root, folder / 'init.cpio')
    env = dict(sources.ENV)
    if local:
        lib = tools / 'usr/lib/x86_64-linux-gnu'
        env.update(LD_LIBRARY_PATH=str(lib), QEMU_MODULE_DIR=str(lib / 'qemu'))
        qemu = tools / 'usr/bin/qemu-system-x86_64'
        return [qemu, '-L', 'tools/usr/share/seabios', '-L', 'tools/usr/share/qemu'], env
    return [qemu], env


def arguments(job):
    _, _, ram, cores = JOBS[job]
    args = ['-no-user-config', '-accel', 'kvm', '-cpu', 'host', '-m', str(ram),
            '-smp', str(cores), '-display', 'none', '-vga', 'none', '-nic', 'none',
            '-no-reboot', '-monitor', 'none', '-serial', f'file:../{job}.serial',
            '-sandbox', 'on,obsolete=deny,elevateprivileges=deny,spawn=deny,resourcecontrol=deny',
            '-kernel', 'tools/boot/vmlinuz-' + sources.KERNEL, '-initrd', 'init.cpio',
            '-append', 'trinity.builder=1 console=ttyS0,115200 panic=5 quiet loglevel=3']
    for name, path, flags in (('workspace', f'../{job}.img', 'cache=none'),
                              ('squash', 'squash', 'readonly=on'),
                              ('medium', 'medium', 'readonly=on'),
                              ('scratch', 'scratch', 'cache=none')):
        args += ['-drive', f'file={path},if=none,id={name},format=raw,{flags}',
                 '-device', f'virtio-blk-pci,drive={name},serial=trinity-{name}']
    return args


def launch(job, phase):
    if not os.access('/dev/kvm', os.R_OK | os.W_OK):
        raise ValueError('need regular-user KVM access')
    if shutil.disk_usage(VM).free < (24 if job == 'live' else 64) << 30:
        raise ValueError('insufficient free space for build')
    disk = VM / (job + '.img')
    serial = disk.with_suffix('.serial')
    stamp = disk.with_suffix('.job')
    sources.verify(DEPOT, 'kernel' if job == 'king' else 'live')
    with tempfile.TemporaryDirectory(dir=VM) as tmp:
        folder = Path(tmp)
        qemu, env = bootstrap(folder)
        seed(job, folder, folder / 'tools')
        with (folder / 'scratch').open('xb') as f:
            f.truncate(6 << 30)
        if state(job)[0] != phase:
            raise ValueError('workspace changed during preparation')
        if phase == 'new':
            if os.path.lexists(serial) or os.path.lexists(stamp):
                raise ValueError('orphaned workspace metadata')
            with disk.open('xb') as f:
                f.truncate(JOBS[job][1] << 30)
            command(['mkfs.ext4', '-q', '-m', '0', '-i', '65536', '-L', 'FORGE', disk])
            with stamp.open('x') as f:
                f.write(identity(job, regular(disk)))
        elif phase == 'interrupted':
            if os.path.lexists(serial):
                regular(serial)
                serial.rename(serial.with_suffix(f'.{time.time_ns()}.log'))
        else:
            raise ValueError('workspace cannot be started')
        with serial.open('xb'):
            pass
        print('Starting', JOBS[job][0], flush=True)
        with sp.Popen(['nice', '-n', '10', *qemu, *arguments(job)], cwd=folder, env=env,
                      stdin=sp.DEVNULL, start_new_session=True) as proc:
            try:
                while proc.poll() is None:
                    try:
                        proc.wait(timeout=60)
                    except sp.TimeoutExpired:
                        status(job)
            except KeyboardInterrupt:
                print('Finishing this guest before leaving its temporary inputs.', flush=True)
                proc.wait()
                raise
        if proc.returncode or status(job) != 'complete':
            raise ValueError('guest stopped before completion, inspect the private serial log')


def run(jobs):
    # Never attach the same disk twice or automatically retry a failed guest.
    fd = os.open(VM / '.forge.lock', os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    with os.fdopen(fd, 'rb') as lock:
        regular(VM / '.forge.lock')
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        phases = {job: status(job) for job in jobs}
        while 'running' in phases.values():
            time.sleep(30)
            for job in jobs:
                if phases[job] == 'running':
                    phases[job] = status(job)
                    if phases[job] not in ('running', 'complete'):
                        raise ValueError('existing job stopped, check its log before resuming')
        if 'failed' in phases.values():
            raise ValueError('guest reported failure, review required')
        for job, phase in phases.items():
            if phase != 'complete':
                launch(job, phase)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', nargs='?', default='status',
                        choices=['status', 'run', 'fetch', 'verify'])
    parser.add_argument('target', nargs='?', default='all', choices=['all', 'live', 'kernel'])
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error('run as a regular user')
    os.umask(0o077)
    jobs = list(JOBS) if args.target == 'all' else ['live' if args.target == 'live' else 'king']
    try:
        with output_parent(BUILD):
            if args.action in ('fetch', 'verify'):
                with output_parent(DEPOT):
                    if args.action == 'fetch':
                        sources.fetch(DEPOT, args.target)
                    else:
                        sources.verify(DEPOT, args.target)
            else:
                with output_parent(VM.parent), output_parent(VM):
                    if args.action == 'run':
                        with output_parent(DEPOT):
                            run(jobs)
                    else:
                        for job in jobs:
                            status(job)
    except BlockingIOError:
        print('Another terminal already owns this build.', file=sys.stderr)
        return 1
    except (OSError, ValueError, sp.CalledProcessError) as exc:
        print('Build stopped.', exc, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0
