"""Test BIOS boot commands and local disk handling without starting QEMU."""

from pathlib import Path
import runpy
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent
lab = runpy.run_path(str(ROOT / 'boot-lab'))
launch_args = lab['launch_args']
validate_mbr = lab['validate_mbr']


class BootTests(unittest.TestCase):
    def test_firmware_owns_boot(self):
        for action in ('install', 'baseline', 'test', 'resume', 'restore'):
            args = launch_args(action)
            self.assertEqual(args[args.index('-nic') + 1], 'none')
            self.assertEqual(args[args.index('-monitor') + 1], 'none')
            self.assertEqual(args[args.index('-serial') + 1], 'none')
            self.assertIn('-sandbox', args)
            self.assertIn('-no-user-config', args)
            for item in ('-kernel', '-initrd', '-append', '-virtfs', '-fsdev',
                         '-netdev', '-incoming', '-qmp', '-usbdevice'):
                self.assertFalse(item in args)
            order = args[args.index('-boot') + 1]
            self.assertTrue(order.startswith('order=c,'))
            self.assertEqual('once=d' in order, action == 'install')
            self.assertEqual('-snapshot' in args, action in ('baseline', 'restore'))
            drives = [args[i+1] for i in range(len(args)) if args[i] == '-drive']
            name = 'trial.img' if action in ('test', 'resume') else 'control.img'
            self.assertEqual(drives[0], 'file=' + name + ',format=raw,if=virtio')
            self.assertEqual(len(drives), 2 if action in ('install', 'test') else 1)
            if len(drives) == 2:
                self.assertIn('media=cdrom,format=raw,readonly=on', drives[1])
                self.assertEqual('kit.iso' in drives[1], action == 'test')
        for action in ('check', '', '/dev/sda', 'unknown'):
            self.assertRaises(ValueError, launch_args, action)

    def test_boot_sector_is_only_a_precondition(self):
        blank = b'\x00' * 512
        for sector in (b'', blank, blank[:510] + b'\x55\xaa'):
            self.assertRaises(ValueError, validate_mbr, sector)
        record = b'\xeb' + blank[1:450] + b'\x83' + blank[451:510] + b'\x55\xaa'
        validate_mbr(record)
        self.assertRaises(ValueError, validate_mbr, record[:-1])
        self.assertRaises(ValueError, validate_mbr, record[:-2] + b'\x00\x00')

    def test_new_checkout_advice(self):
        advice = lab['setup_steps'](['qemu-system-x86', 'qemu-system-gui', 'golang-go'],
                                    ['workstation-installer', 'security-guardian'], True)
        self.assertEqual(len(advice), 4)
        self.assertIn('sudo apt install qemu-system-x86 qemu-system-gui golang-go', advice[0])
        self.assertIn('./boot-lab install --fetch', advice[1])
        for line, name in zip(advice[2:], ('workstation-installer', 'security-guardian')):
            self.assertTrue(line.endswith('freecomputation/' + name + '.git ../' + name))

    def test_no_setup_for_existing_lab(self):
        self.assertEqual(lab['setup_steps']([], [], False), [])
        advice = lab['setup_steps'](['golang-go'], [], False)
        self.assertEqual(len(advice), 1)
        self.assertIn('sudo apt install golang-go', advice[0])


class DiskTests(unittest.TestCase):
    def test_readiness_stops_before_setup(self):
        run = lab['run']
        with mock.patch.dict(run.__globals__, requirements=lambda action: ['unavailable'],
                             output_parent=mock.Mock(side_effect=AssertionError)):
            self.assertRaises(ValueError, run, 'test')

    def test_existing_control_survives(self):
        create = lab['create_control']
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'control.img'
            path.write_bytes(b'known good')
            with mock.patch.dict(create.__globals__, CONTROL=path):
                self.assertRaises(ValueError, create, False)
            self.assertEqual(path.read_bytes(), b'known good')

    def test_regular_file_and_lock_are_required(self):
        check = lab['check_disk']
        with tempfile.TemporaryDirectory() as tmp:
            disk = Path(tmp) / 'test.img'
            link = Path(tmp) / 'link.img'
            disk.write_bytes(b'\xeb' + b'\x00' * 449 + b'\x83' + b'\x00' * 59 + b'\x55\xaa')
            disk.chmod(0o600)
            link.symlink_to(disk)
            with mock.patch.dict(check.__globals__, SIZE=512):
                self.assertRaises(ValueError, check, link)
                with mock.patch.object(lab['forge'], 'busy', return_value=True):
                    self.assertRaises(ValueError, check, disk)
                with mock.patch.object(lab['forge'], 'busy', return_value=False):
                    check(disk)
                    disk.chmod(0o644)
                    self.assertRaises(ValueError, check, disk)


if __name__ == '__main__':
    unittest.main()
