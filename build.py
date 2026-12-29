"""Build a reproducible package using only explicit source files."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
CONF = 'etc/apt/apt.conf.d/99phreax'
NAME = 'phreax-profile_0.1~dev1_all.deb'
CONTROL = """Package: phreax-profile
Version: 0.1~dev1
Architecture: all
Maintainer: PHREAX Development <build@example.invalid>
Depends: apt, python3 (>= 3.8)
Section: admin
Priority: optional
Description: PHREAX GNU/Linux package authentication defaults and local diagnostics
 Development profile for a clean Trisquel build. Noqed is independently managed.
"""


def build(out):
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as d:
        tree = Path(d) / 'profile'
        files = {
            CONF: (ROOT / '99phreax').read_bytes(),
            'usr/bin/phreax': (ROOT / 'phreax').read_bytes(),
            'usr/share/doc/phreax-profile/copyright': (ROOT / 'LICENSE').read_bytes(),
            'DEBIAN/control': CONTROL.encode(),
            'DEBIAN/conffiles': ('/' + CONF + '\n').encode(),
        }
        for name, data in files.items():
            p = tree / name
            p.parent.mkdir(exist_ok=True, parents=True)
            p.write_bytes(data)
            p.chmod(0o755 if name == 'usr/bin/phreax' else 0o644)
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
    package = build(ROOT / 'build')
    print(hashlib.sha256(package.read_bytes()).hexdigest(), package.name)
