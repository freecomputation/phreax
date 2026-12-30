"""Build a reproducible package using only explicit source files."""
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
CONF = 'etc/apt/apt.conf.d/99trinity'
NAME = 'trinity-profile_0.1~dev1_all.deb'
CONTROL = """Package: trinity-profile
Version: 0.1~dev1
Architecture: all
Maintainer: Trinity Development <build@example.invalid>
Depends: apt, python3 (>= 3.8)
Section: admin
Priority: optional
Description: Trinity GNU/Linux package authentication defaults and local diagnostics
 Development profile for a clean Trisquel build. security-guardian is independently managed.
"""


DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


@contextmanager
def output_parent(out):
    """Open a developer-controlled output directory under a trusted parent."""
    base = os.open(out.parent, DIR_FLAGS)
    try:
        try:
            os.mkdir(out.name, mode=0o700, dir_fd=base)
        except FileExistsError:
            pass
        fd = os.open(out.name, DIR_FLAGS, dir_fd=base)
        try:
            info = os.fstat(fd)
            if info.st_uid != os.geteuid() or info.st_mode & 0o002:
                raise ValueError('unsafe output parent')
            yield fd
        finally:
            os.close(fd)
    finally:
        os.close(base)


def build(out):
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as d:
        tree = Path(d) / 'profile'
        files = {
            CONF: (ROOT / '99trinity').read_bytes(),
            'usr/bin/trinityctl': (ROOT / 'trinityctl').read_bytes(),
            'usr/share/doc/trinity-profile/copyright': (ROOT / 'LICENSE').read_bytes(),
            'DEBIAN/control': CONTROL.encode(),
            'DEBIAN/conffiles': ('/' + CONF + '\n').encode(),
        }
        for name, data in files.items():
            p = tree / name
            p.parent.mkdir(exist_ok=True, parents=True)
            p.write_bytes(data)
            p.chmod(0o755 if name == 'usr/bin/trinityctl' else 0o644)
        for p in [tree, *tree.rglob('*')]:
            if p.is_dir():
                p.chmod(0o755)
        temp = Path(d) / NAME
        subprocess.run(['/usr/bin/dpkg-deb', '--root-owner-group', '-Zgzip',
                        '--build', str(tree), str(temp)], check=True,
                       env={'PATH': '/usr/bin:/bin', 'SOURCE_DATE_EPOCH': '1704067200', 'LC_ALL':'C'})
        os.replace(temp, out / NAME)
    return out / NAME


if __name__ == '__main__':
    out = ROOT / 'build'
    try:
        with output_parent(out):
            package = build(out)
    except (OSError, ValueError):
        raise SystemExit('Package build failed: cannot use the output directory') from None
    print(hashlib.sha256(package.read_bytes()).hexdigest(), package.name)
