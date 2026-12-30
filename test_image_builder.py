"""Offline checks of image-builder's authenticated inputs and guest image preparation."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from image_builder import sources as src
from image_builder import workers


class TestInputs(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.folder = Path(temporary.name)
        self.addCleanup(temporary.cleanup)

    def test_scopes_and_pins(self):
        for scope, count in (('kernel', 191), ('live', 959), ('all', 1042),
                             ('hurd', 19), ('guix', 26)):
            pins = src.packages(scope)
            self.assertEqual(len(pins), count)
            self.assertEqual(len({p.filename for p in pins.values()}), count)
            for item in pins.values():
                self.assertEqual(Path(item.filename).name, item.filename)
        shared = set(src.packages('guix')) & set(src.packages('all'))
        self.assertEqual({spec.split('=')[0] for spec in shared}, {'libssl-dev', 'zlib1g-dev'})
        for spec in shared:
            self.assertEqual(src.packages('guix')[spec], src.packages('all')[spec])
        self.assertEqual(len(src.inputs('all')), 1085)
        self.assertIn('linux-image-' + src.KERNEL + '=' + src.VERSION,
                      src.inputs('kernel'))
        self.assertEqual(set(src.packages('hurd')) & set(src.packages('all')), set())
        self.assertNotIn('guix', {key.split('=')[0] for key in src.packages('live')})
        self.assertTrue(all(pin.filename.endswith('_hurd-amd64.deb')
                            for pin in src.packages('hurd').values()))

    def test_lock_rejects_duplicates_and_malformed_names(self):
        original = src.LOCK.read_text('ascii')
        first = original.splitlines()[1]
        path = self.folder / 'pins'
        for value in (original + first, original.replace(' abrowser ', ' ../outside '),
                      original.replace(' abrowser ', ' --unsafe ', 1),
                      original.replace(' amd64 ', ' any ', 1), original[:150]):
            with self.subTest(prefix=value[:60]):
                path.write_text(value)
                with self.assertRaises(ValueError):
                    src.packages('live', path)

    def test_type_size_and_digest(self):
        item = src.Input('file', 2, hashlib.sha256(b'OK').hexdigest())
        path = self.folder / 'file'
        with self.assertRaises(FileNotFoundError):
            item.verify(self.folder)
        path.write_bytes(b'OK')
        self.assertEqual(path, item.verify(self.folder))
        for invalid in (b'NO', b'OK\n'):
            path.write_bytes(invalid)
            with self.assertRaises(ValueError):
                item.verify(self.folder)
        path.unlink()
        other = self.folder / 'other'
        other.write_bytes(b'OK')
        path.symlink_to(other)
        with self.assertRaises(OSError):
            item.verify(self.folder)
        path.unlink()
        os.mkfifo(path)
        with self.assertRaises(ValueError):
            item.verify(self.folder)

    def test_pinned_signer_required_even_if_verifier_succeeds(self):
        with mock.patch.object(subprocess, 'run') as run:
            valid = '[GNUPG:] VALIDSIG ' + src.IMAGE_SIGNER + ' 2026-04-08 0\n'
            run.return_value.stdout = valid
            src.signer(['image.asc', 'image'], src.IMAGE_SIGNER)
            self.assertTrue(run.call_args.kwargs['check'])
            for status in ('', valid + valid, valid.replace(src.IMAGE_SIGNER, src.ARCHIVE_SIGNER)):
                run.return_value.stdout = status
                with self.assertRaises(ValueError):
                    src.signer(['image.asc', 'image'], src.IMAGE_SIGNER)

    def test_apt_configs_are_disjoint_and_leave_no_host_hooks(self):
        for purpose in ('ecne', 'ports'):
            folder = self.folder / purpose
            env = src.apt_config(folder)
            sources = folder / 'ecne.sources'
            if purpose == 'ports':
                src.port_config(folder, folder / 'ports.gpg')
            text = sources.read_text()
            self.assertIn('Components: main\n', text)
            self.assertNotIn('Trusted:', text)
            self.assertIn('Signed-By: ', text)
            self.assertEqual('debian-ports/' in text, purpose == 'ports')
            self.assertEqual('ecne-security' in text, purpose == 'ecne')
            config = subprocess.check_output(['apt-config', 'dump'], env=env, text=True)
            self.assertIn('Acquire::Check-Valid-Until "true";', config)
            self.assertIn('Acquire::Check-Date "true";', config)
            self.assertNotIn('Post-Invoke', config)
            self.assertIn(str(sources), config)
            self.assertNotIn('/var/lib/apt', config)
            if purpose == 'ports':
                self.assertIn('APT::Architecture "hurd-amd64";', config)

    def test_hurd_only_takes_explicit_paths(self):
        for path in ('usr/bin/bash', 'hurd/ext2fs.static', 'usr/share/doc/bash/copyright',
                     'usr/lib/x86_64-gnu/libc.so.0.3'):
            self.assertEqual(workers.hurd_file(path, 'bash'), path)
        for path in ('etc/shadow', 'usr/lib/x86_64-gnu/../libc.so.0.3', 'usr/bin/curl',
                     '/usr/bin/bash', 'hurd/ftpfs', 'usr/share/doc/other/copyright'):
            self.assertIsNone(workers.hurd_file(path, 'bash'))

    def test_no_links_in_initramfs(self):
        tree = self.folder / 'root'
        tree.mkdir()
        (tree / 'init').symlink_to('../unexpected')
        with self.assertRaises(ValueError):
            workers.initramfs(tree, self.folder / 'initramfs')


if __name__ == '__main__':
    unittest.main()
