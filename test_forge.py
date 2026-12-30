"""Offline regression checks for private workspaces, job control and artwork."""
import fcntl
import struct
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET

from image_builder import artwork, forge


class Forge(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        patcher = mock.patch.object(forge, 'VM', self.folder)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.disk = self.folder / 'live.img'
        self.serial = self.disk.with_suffix('.serial')

    def workspace(self):
        # Sparse fixture. No physical disk or guest is opened.
        with self.disk.open('xb') as stream:
            stream.truncate(forge.JOBS['live'][1] << 30)
        self.disk.with_suffix('.job').write_text(forge.identity('live', self.disk.stat()))

    def test_stopped_and_completed(self):
        self.assertEqual(forge.state('live')[0], 'new')
        self.workspace()
        self.assertEqual(forge.state('live')[0], 'interrupted')
        self.serial.write_text('Trinity guest exit 1\n')
        with self.assertRaisesRegex(ValueError, 'failure'):
            forge.run(['live'])
        self.serial.write_text('Trinity guest exit 0\n')
        self.assertEqual(forge.state('live')[0], 'failed')
        self.serial.write_bytes(b'Trinity guest complete\r\nTrinity guest exit 0\r\n[ 42.6] reboot: Power down\n')
        with mock.patch.object(forge, 'launch') as launch:
            forge.run(['live'])
            launch.assert_not_called()

    def test_active_guest_is_not_restarted_or_retried(self):
        self.workspace()
        self.serial.write_bytes(b'100 Unpacking fixture\nprivate-data\n')
        with mock.patch.object(forge, 'busy', return_value=True):
            self.assertEqual(forge.state('live'), ('running', ' · progress mark 100'))
        with mock.patch.object(forge, 'busy', side_effect=[True, False]), \
                mock.patch.object(forge.time, 'sleep'), mock.patch.object(forge, 'launch') as launch:
            with self.assertRaisesRegex(ValueError, 'existing job stopped'):
                forge.run(['live'])
            launch.assert_not_called()

    def test_linux_lock_query(self):
        self.workspace()
        self.assertFalse(forge.busy(self.disk))
        # Use an independent open-file-description lock, as QEMU does.
        with self.disk.open('rb') as f:
            fcntl.fcntl(f, fcntl.F_OFD_SETLK, struct.pack('hhqqi4x', fcntl.F_RDLCK, 0, 100, 2, 0))
            self.assertTrue(forge.busy(self.disk))
        self.assertFalse(forge.busy(self.disk))

    def test_refuse_alien_workspace(self):
        self.workspace()
        self.disk.with_suffix('.job').write_text('foreign\n')
        with self.assertRaises(ValueError):
            forge.state('live')
        backup = self.disk.rename(self.folder / 'original')
        self.disk.symlink_to(backup.name)
        with self.assertRaises(ValueError):
            forge.state('live')
        self.assertTrue(backup.is_file())

    def test_serial_link_and_lock_link(self):
        self.workspace()
        sentinel = self.folder / 'outside'
        sentinel.write_bytes(b'untouched')
        self.serial.symlink_to(sentinel.name)
        with self.assertRaises(ValueError):
            forge.state('live')
        (self.folder / '.forge.lock').symlink_to(sentinel.name)
        with self.assertRaises(OSError):
            forge.run(['live'])
        self.assertEqual(sentinel.read_bytes(), b'untouched')

    def test_only_fixed_guest_disks(self):
        for name in forge.JOBS:
            args = forge.arguments(name)
            self.assertEqual(args[args.index('-nic') + 1], 'none')
            self.assertEqual(args[args.index('-monitor') + 1], 'none')
            self.assertEqual(args.count('-drive'), 4)
            self.assertIn('trinity.builder=1', args[args.index('-append') + 1])
            self.assertIn('-sandbox', args)
            self.assertFalse(any('/dev/' in word for word in args))
            for disk in ('squash', 'medium'):
                self.assertIn(f'file={disk},if=none,id={disk},format=raw,readonly=on', args)

    def test_guest_scripts(self):
        for name in ('kernel/control.sh', 'kernel/build-kernel.sh', 'image_builder/guest/prepare.sh'):
            subprocess.run(['bash', '-n', forge.ROOT / name], check=True)
        subprocess.run(['dash', '-n', forge.workers.GUEST / 'init'], check=True)

    def test_original_scenes_are_standalone(self):
        for kind in ('boot', 'desktop-landscape', 'night', 'halo', 'splash'):
            svg = artwork.art(kind)
            self.assertEqual(svg, artwork.art(kind))
            self.assertNotIn(b'href', svg)
            self.assertNotIn(b'<script', svg)
            self.assertNotIn(b'private/', svg)
            root = ET.fromstring(svg)
            self.assertEqual(root.tag, '{http://www.w3.org/2000/svg}svg')
        with self.assertRaises(ValueError):
            artwork.art('../file')


if __name__ == '__main__':
    unittest.main()
