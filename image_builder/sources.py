"""Check the Ecne control, archive signatures and pinned package bytes.

Acquisition is explicit. Verification and image assembly never contact the network.
"""
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import re
import stat
import subprocess
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / 'image_builder' / 'ecne.lock'
KEYRING = Path('/usr/share/keyrings/trisquel-archive-keyring.gpg')
IMAGE_SIGNER = 'D24DDAC9226D5BA5E9F3BED3F5DAAAF74AD4C938'
ARCHIVE_SIGNER = '60364C9869F92450421F0C22B138CA450C05112F'
MIRROR = 'https://mirror.csclub.uwaterloo.ca/trisquel/packages/'
ISO_MIRROR = 'https://mirror.fsf.org/trisquel-images/'
SUITES = ('ecne', 'ecne-updates', 'ecne-security')
KERNEL = '6.8.0-155-generic'
VERSION = '6.8.0-155.155trisquel39'
BOOTSTRAP = ('linux-image-' + KERNEL, 'squashfs-tools')
ENV = {'PATH': '/usr/sbin:/usr/bin:/sbin:/bin', 'LC_ALL': 'C'}


@dataclass(frozen=True)
class Input:
    filename: str
    size: int
    sha256: str

    def verify(self, folder, progress=None):
        path = folder / self.filename
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as f:
            info = os.fstat(f.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size != self.size:
                raise ValueError('wrong input type or size for ' + self.filename)
            if digest(f, progress) != self.sha256:
                raise ValueError('wrong digest for ' + self.filename)
        return path


ISO = Input('trisquel_12.0_amd64.iso', 3650289664,
            'ff5a24ef41101868c01389fc215dad72de9874c50e3049e666cd4202f8232235')
SIGNATURE = Input(ISO.filename + '.asc', 833,
                  '129bec6c0470d31e35f9a7ab86b7b393fddd786bf392437db98bc84943cf9344')
PORTS_SIGNER = '5FFACC4B97F15BF3636639EBC6894E6BB25B9C99'
PORTS_KEYS = Input('debian-ports-archive-keyring_2026.02.04_all.deb', 39100,
                   '9b3feecd398b14969acc3141d42ed493f322c5a2140a33d4fda4bef2ea9441a6')
PORTS_URL = 'https://deb.debian.org/debian/pool/main/d/debian-ports-archive-keyring/'
SOURCES = (
    Input('linux_' + VERSION + '.dsc', 8334,
          'ccb5dbbc33e4f67d871351eeba87c35418c865dbb0b905fd310385794913ff5a'),
    Input('linux_' + VERSION + '.tar.xz', 147267864,
          '40c57170ef9d2bbe500da2e02c002292560f6ad24be68d600d5a66d15a333186'),
)


def digest(f, progress=None):
    sha = hashlib.sha256()
    count = 0
    if progress is not None:
        progress(0)
    for block in iter(lambda: f.read(1024 * 1024), b''):
        sha.update(block)
        if progress is not None:
            count += len(block)
            progress(count)
    return sha.hexdigest()


def packages(scope, lock=None):
    extra = {'hurd': 'H', 'guix': 'G'}
    if lock is None:
        lock = LOCK.with_name(scope + '.lock') if scope in extra else LOCK
    if scope not in ('live', 'kernel', 'all', *extra):
        raise ValueError('unknown scope')
    groups = (extra[scope],) if scope in extra else ('K', 'L', 'KL')
    arches = ('hurd-amd64',) if scope == 'hurd' else ('amd64', 'all')
    results = {}
    seen = set()
    for line in lock.read_text('ascii').splitlines():
        if line.startswith('#'):
            continue
        group, name, version, arch, size, checksum, source, src_version = line.split()
        if (group not in groups or arch not in arches
                or name in seen or not re.fullmatch('[a-f0-9]{64}', checksum)
                or not re.fullmatch('[1-9][0-9]{0,9}', size)
                or not all(re.fullmatch(r'[a-z0-9][a-z0-9+.-]+', p) for p in (name, source))
                or not all(re.fullmatch(r'[0-9][A-Za-z0-9.+~:-]*', v)
                           for v in (version, src_version))):
            raise ValueError('invalid or duplicate package pin for ' + name)
        seen.add(name)
        if (scope in extra or scope == 'all' or name in BOOTSTRAP or
                ('L' if scope == 'live' else 'K') in group):
            filename = f"{name}_{version.replace(':', '%3a')}_{arch}.deb"
            results[name + '=' + version] = Input(filename, int(size), checksum)
    if not seen or (scope not in extra and not set(BOOTSTRAP) <= seen):
        raise ValueError('incomplete bootstrap set')
    return results


def signer(paths, fingerprint, keyring=KEYRING):
    result = subprocess.run(['gpgv', '--keyring', keyring, '--status-fd', '1', *paths],
                            check=True, stdout=subprocess.PIPE, text=True, env=ENV)
    valid = [row.split()[2] for row in result.stdout.splitlines()
             if row.startswith('[GNUPG:] VALIDSIG ')]
    if valid != [fingerprint]:
        raise ValueError('unexpected signature')


def inputs(scope):
    if scope not in ('all', 'live', 'kernel'):
        raise ValueError('unknown build target')
    pins = packages(scope)
    if scope != 'kernel':
        for group in ('guix', 'hurd'):
            for spec, item in packages(group).items():
                if pins.setdefault(spec, item) != item:
                    raise ValueError('conflicting package pins for ' + spec)
    return pins


def verify(depot, scope):
    print('Checking the signed Trisquel control', flush=True)
    signer([SIGNATURE.verify(depot), ISO.verify(depot)], IMAGE_SIGNER)
    if scope != 'live':
        for item in SOURCES:
            item.verify(depot)
    pins = inputs(scope)
    for item in pins.values():
        item.verify(depot)
    print('Verified', len(pins), 'package inputs', flush=True)
    return pins


def apt_config(folder):
    """Keep state, package lists, logs, hooks and sources isolated from host APT."""
    if not re.fullmatch(r'[/A-Za-z0-9_.+-]+', str(folder.resolve())):
        raise ValueError('use a plain directory name for the acquisition workspace')
    for child in ('empty', 'cache', 'log', 'lists/partial'):
        (folder / child).mkdir(parents=True)
    for child in ('status', 'main', 'preferences'):
        (folder / child).touch()
    (folder / 'ecne.sources').write_text(
        f"Types: deb deb-src\nURIs: {MIRROR}\nSuites: {' '.join(SUITES)}\n"
        f"Architectures: amd64\nComponents: main\nSigned-By: {KEYRING}\n")
    dirs = {'Etc::Parts': 'empty', 'Etc::Main': 'main', 'Etc::SourceList': 'ecne.sources',
            'Etc::SourceParts': 'empty', 'Etc::Preferences': 'preferences',
            'Etc::PreferencesParts': 'empty', 'Etc::netrc': 'empty/auth.conf',
            'Etc::netrcparts': 'empty', 'State': '.', 'State::status': 'status',
            'Cache': 'cache', 'Log': 'log'}
    config = folder / 'apt.conf'
    config.write_text(''.join(f'Dir::{k} "{folder.resolve() / v}";\n'
                              for k, v in dirs.items()) +
                      'Acquire::Languages "none";\nAcquire::Check-Date "true";\n'
                      'Acquire::Check-Valid-Until "true";\nAcquire::Retries "1";\n')
    return dict(ENV, APT_CONFIG=str(config.resolve()))


def download(item, url, folder, progress=None):
    # Boot-lab opts into curl's transfer meter and byte counts for the local hash.
    quiet = ['--silent'] if progress is None else []
    subprocess.run(['curl', '-q', '--fail', '--location', '--proto', '=https',
                    '--show-error', *quiet, '--max-filesize', str(item.size),
                    '--output', folder / item.filename, url + item.filename],
                   check=True, env=ENV)
    return item.verify(folder, progress)


def acquire_debs(pins, depot, folder, env):
    missing = [p for p, item in pins.items() if not (depot / item.filename).exists()]
    for offset in range(0, len(missing), 80):
        batch = missing[offset:offset + 80]
        subprocess.run(['apt-get', 'download', *batch], env=env, cwd=folder, check=True)
        for key in batch:
            item = pins[key]
            os.link(item.verify(folder), depot / item.filename)


def port_config(folder, keyring):
    with (folder / 'apt.conf').open('a') as f:
        f.write('APT::Architecture "hurd-amd64";\nAPT::Architectures { "hurd-amd64"; };\n')
    (folder / 'ecne.sources').write_text(
        'Types: deb\nURIs: https://deb.debian.org/debian-ports/\n'
        'Suites: unstable unreleased\nArchitectures: hurd-amd64\n'
        f'Components: main\nSigned-By: {keyring}\n')


def fetch_hurd(depot):
    """Separate authenticated root. No Debian source or key is installed in Trinity."""
    with tempfile.TemporaryDirectory(dir=depot) as tmp:
        folder = Path(tmp).resolve()
        env = apt_config(folder)
        key_package = download(PORTS_KEYS, PORTS_URL, folder)
        keyring = folder / 'ports.gpg'
        with subprocess.Popen(['dpkg-deb', '--fsys-tarfile', key_package], env=ENV,
                              stdout=subprocess.PIPE) as proc:
            with tarfile.open(fileobj=proc.stdout, mode='r|') as archive:
                for member in archive:
                    if member.name == './usr/share/keyrings/debian-ports-archive-keyring.pgp':
                        if not member.isfile() or member.size != 3560:
                            raise ValueError('unexpected port keyring')
                        with keyring.open('xb') as f:
                            f.write(archive.extractfile(member).read())
            proc.stdout.read()
            if proc.wait() or not keyring.exists():
                raise ValueError('missing port keyring')
        port_config(folder, keyring)
        subprocess.run(['apt-get', 'update', '--error-on=any'], env=env,
                       cwd=folder, check=True)
        for suite in ('unstable', 'unreleased'):
            release, = (folder / 'lists').glob('*_dists_' + suite + '_InRelease')
            signer([release], PORTS_SIGNER, keyring)
        acquire_debs(packages('hurd'), depot, folder, env)


def fetch(depot, scope):
    """Fetch exact reviewed versions from signed indexes. Never advance a pin."""
    with tempfile.TemporaryDirectory(dir=depot) as tmp:
        folder = Path(tmp).resolve()
        env = apt_config(folder)
        for item in (SIGNATURE, ISO):
            if (depot / item.filename).exists():
                item.verify(depot)
                continue
            os.link(download(item, ISO_MIRROR, folder), depot / item.filename)
        signer([depot / SIGNATURE.filename, depot / ISO.filename], IMAGE_SIGNER)
        subprocess.run(['apt-get', 'update', '--error-on=any'], env=env,
                       cwd=folder, check=True)
        for suite in SUITES:
            release, = (folder / 'lists').glob('*_dists_' + suite + '_InRelease')
            signer([release], ARCHIVE_SIGNER)
        if scope != 'live' and any(not (depot / p.filename).exists() for p in SOURCES):
            subprocess.run(['apt-get', 'source', '--download-only', 'linux=' + VERSION],
                           env=env, cwd=folder, check=True)
            for item in SOURCES:
                new = item.verify(folder)
                if not (depot / item.filename).exists():
                    os.link(new, depot / item.filename)
        pins = packages(scope)
        if scope != 'kernel':
            pins.update(packages('guix'))
        acquire_debs(pins, depot, folder, env)
    if scope != 'kernel':
        fetch_hurd(depot)
    verify(depot, scope)
