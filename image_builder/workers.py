"""Build guest-launcher payloads. Only data files cross the GNU/Linux and Hurd boundary."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import tarfile
import tempfile

from .sources import ENV, ROOT, digest, packages

GUEST = ROOT / 'image_builder' / 'guest'
LIB = 'usr/lib/x86_64-gnu/'
SERVERS = ('auth proc term exec pflocal init startup crash null random fifo storeio '
           'mach-defpager proxy-defpager symlink devnode').split()
STATIC = ('pci-arbiter.static', 'acpi.static', 'rumpdisk.static', 'ext2fs.static')
BINS = ('bash', 'uname', 'settrans', 'wc', 'sha256sum', 'base64', 'tr')
MACH = 'boot/gnumach-1.8-amd64-up.gz'
LOADER = 'ld-x86-64.so.1'
LIB_NAME = re.compile(r'[a-zA-Z0-9_+-][a-zA-Z0-9_.+-]*\.so[0-9.]*')
LIMIT = 32 * 1024 * 1024


def copy(src, dest, mode=0o644):
    dest.parent.mkdir(parents=True, exist_ok=True)
    with src.open('rb') as inp, dest.open('xb') as out:
        shutil.copyfileobj(inp, out)
    dest.chmod(mode)


def initramfs(source, target):
    entries = sorted(str(p.relative_to(source)) for p in source.rglob('*'))
    if any('\n' in e or (source / e).is_symlink() for e in entries):
        raise ValueError('invalid initramfs entry')
    with target.open('xb') as f:
        sp.run(['cpio', '--quiet', '--reproducible', '-o', '--format=newc', '--owner=0:0'],
               cwd=source, env=ENV, input=('\n'.join(entries) + '\n').encode(),
               stdout=f, check=True)


def linux(folder, kernel, busybox, kind='linux'):
    if kind not in ('linux', 'system-kernel'):
        raise ValueError('unexpected Linux worker')
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        root = Path(tmp)
        for directory in ('bin', 'dev', 'proc'):
            (root / directory).mkdir(mode=0o755)
        copy(busybox, root / 'bin/busybox', 0o755)
        copy(GUEST / 'linux-init', root / 'init', 0o755)
        copy(GUEST / 'worker.sh', root / 'worker.sh')
        (root / 'role').write_text(kind + '\n')
        initramfs(root, folder / (kind + '.cpio'))
        copy(kernel, folder / (kind + '.vmlinuz'))


def hurd_file(name, package):
    if name.startswith(LIB) and LIB_NAME.fullmatch(name[len(LIB):]):
        return name
    if (name in (MACH, 'usr/sbin/console-run', 'usr/share/doc/' + package + '/copyright')
            or name in {'hurd/' + p for p in SERVERS + list(STATIC)}
            or name in {'usr/bin/' + cmd for cmd in BINS}):
        return name
    return None


def extract_hurd(depot, root):
    # Never run a foreign maintainer script or unpack the packages into the host.
    # Delay the small allowlist of in-directory library links until all writes finish.
    links = {}
    for spec, pin in packages('hurd').items():
        package = spec.split('=')[0]
        source = pin.verify(depot)
        with sp.Popen(['dpkg-deb', '--fsys-tarfile', source], stdout=sp.PIPE, env=ENV) as proc:
            try:
                with tarfile.open(fileobj=proc.stdout, mode='r|') as tar:
                    for member in tar:
                        name = hurd_file(member.name.removeprefix('./'), package)
                        if name is None:
                            continue
                        path = root / name
                        if member.issym():
                            if (not name.startswith(LIB) or not LIB_NAME.fullmatch(member.linkname)
                                    or path in links):
                                raise ValueError('unexpected library link')
                            links[path] = member.linkname
                        else:
                            if not member.isfile() or not 0 < member.size <= LIMIT:
                                raise ValueError('unexpected Hurd file type or size')
                            path.parent.mkdir(parents=True, exist_ok=True)
                            with path.open('xb') as out:
                                shutil.copyfileobj(tar.extractfile(member), out)
                            path.chmod(0o755 if member.mode & 0o111 else 0o644)
                while proc.stdout.read(65536):
                    pass
            finally:
                proc.stdout.close()
            if proc.wait():
                raise ValueError('failed reading Hurd input')
        if package == 'libgcc-s1':
            # The Debian package links this notice to gcc-17-base.
            copy(root / 'usr/share/doc/gcc-17-base/copyright',
                 root / 'usr/share/doc/libgcc-s1/copyright')
        if not (root / 'usr/share/doc' / package / 'copyright').is_file():
            raise ValueError('missing license for ' + package)
    for path, target in links.items():
        path.symlink_to(target)
    for path in root.rglob('*'):
        if path.is_symlink():
            if not path.is_file():
                raise ValueError('unresolved Hurd library link')
            continue
        if path.is_file():
            with path.open('rb') as f:
                if f.read(4) != b'\x7fELF':
                    continue
            data = sp.check_output(['readelf', '-d', path], text=True, env=ENV)
            for needed in re.findall(r'Shared library: \[(.+?)\]', data):
                if not LIB_NAME.fullmatch(needed) or not (root / LIB / needed).is_file():
                    raise ValueError('missing Hurd library ' + needed)


def hurd_root(root):
    for directory in ('etc/hurd', 'usr/libexec', 'dev', 'root', 'tmp', 'proc',
                      'servers/socket', 'var/run', 'run', 'mnt', 'home', 'var/tmp'):
        (root / directory).mkdir(exist_ok=True, parents=True)
    for file in ('servers/exec', 'servers/startup', 'dev/console', 'dev/null', 'dev/fd'):
        (root / file).touch()
    for path, target in {'lib': 'usr/lib', 'bin': 'usr/bin', 'sbin': 'usr/sbin',
                         'usr/bin/sh': 'bash', 'usr/libexec/runsystem': '../../etc/hurd/runsystem',
                         'usr/libexec/console-run': '../sbin/console-run',
                         'usr/lib/' + LOADER: 'x86_64-gnu/' + LOADER}.items():
        (root / path).symlink_to(target)
    (root / 'etc/passwd').write_text('root:x:0:0:root:/root:/bin/bash\n')
    (root / 'etc/group').write_text('root:x:0:\n')
    (root / 'etc/shadow').write_text('root:!:20000:0:99999:7:::\n')
    (root / 'etc/shadow').chmod(0o600)
    (root / 'etc/hostname').write_text('trinity-hurd\n')
    (root / 'etc/fstab').write_text('/dev/wd0 / ext2 rw 1 1\n')
    copy(GUEST / 'hurd-init', root / 'etc/hurd/runsystem', 0o755)
    copy(GUEST / 'worker.sh', root / 'worker.sh')


def hurd(folder, depot):
    """Produce a GRUB multiboot disc and a transient, single-purpose ext2 root."""
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        root = Path(tmp) / 'system'
        cd = Path(tmp) / 'disc'
        root.mkdir()
        extract_hurd(depot, root)
        hurd_root(root)
        copy(root / MACH, cd / 'boot/gnumach.gz')
        copy(root / LIB / LOADER, cd / 'boot/ld.so')
        for filename in STATIC:
            copy(root / 'hurd' / filename, cd / 'hurd' / filename)
        copy(GUEST / 'hurd.cfg', cd / 'boot/grub/grub.cfg')
        sp.run(['grub-script-check', cd / 'boot/grub/grub.cfg'], env=ENV, check=True)
        iso = Path(tmp) / 'boot.iso'
        sp.run(['grub-mkrescue', '-d', '/usr/lib/grub/i386-pc', '-o', iso, cd],
               check=True, env=ENV, stdout=sp.DEVNULL)
        os.link(iso, folder / 'hurd.iso')
        image = Path(tmp) / 'system.raw'
        with image.open('xb') as f:
            f.truncate(128 * 1024 * 1024)
        sp.run(['mke2fs', '-q', '-t', 'ext2', '-o', 'hurd', '-I', '128', '-b', '4096',
                '-O', 'none,sparse_super', '-d', root, image], check=True, env=ENV)
        # Normalize uid and gid in this newly created image when testing as a user.
        if os.geteuid() != 0 or os.getegid() != 0:
            paths = ['/'] + ['/' + str(p.relative_to(root)) for p in root.rglob('*')]
            if any(not re.fullmatch(r'/[A-Za-z0-9_.+/-]*', p) for p in paths):
                raise ValueError('unexpected filesystem name')
            commands = ''.join(f'set_inode_field {p} {field} 0\n' for p in paths
                               for field in ('uid', 'gid'))
            result = sp.run(['debugfs', '-w', '-f', '-', image], env=ENV, input=commands,
                            text=True, capture_output=True, check=True)
            if any(not line.startswith('debugfs ') for line in result.stderr.splitlines()):
                raise ValueError('could not normalize Hurd ownership')
        sp.run(['e2fsck', '-fn', image], env=ENV, check=True, stdout=sp.DEVNULL)
        os.link(image, folder / 'hurd.raw')
        shutil.copytree(root / 'usr/share/doc', folder / 'licenses')


def manifest(folder):
    result = {}
    for name in ('linux.vmlinuz', 'linux.cpio', 'hurd.iso', 'hurd.raw',
                 'system-kernel.vmlinuz', 'system-kernel.cpio'):
        path = folder / name
        if path.exists():
            path.chmod(0o644)
            with path.open('rb') as f:
                result[name] = {'bytes': path.stat().st_size, 'sha256': digest(f)}
    path = folder / 'manifest.json'
    with path.open('x') as f:
        json.dump(result, f, sort_keys=True, indent=2)
        f.write('\n')
    path.chmod(0o644)
