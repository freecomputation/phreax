"""Test BIOS boot commands and local disk handling without starting QEMU."""

import hashlib
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent
lab = runpy.run_path(str(ROOT / 'boot-lab'))
launch_args = lab['launch_args']
validate_mbr = lab['validate_mbr']
boot_status = lab['boot_status']
MIB, amount = boot_status.MIB, boot_status.amount
rate, describe = boot_status.rate, boot_status.describe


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


class MeterTests(unittest.TestCase):
    def test_transfer_sample(self):
        total = 16 * MIB
        old = ('TEMP', 3 * MIB, [])
        now = ('TEMP', 8 * MIB, [])
        line = describe(now, total, old, 5)
        self.assertIn('50.0%', line)
        self.assertIn('1.00 MiB/s', line)
        self.assertIn('ETA 0:08', line)
        self.assertFalse('100.0%' in amount(total - 1, total))
        self.assertEqual(rate(1, 0, 2), '')

    def test_stalled_partial_and_unknown(self):
        old = ('TEMP', 10, [])
        self.assertIn('No growth for 16s', describe(old, 100, old, 16))
        self.assertFalse('No growth' in describe(old, 100, old, 2))
        self.assertIn('Multiple', describe(('MULTIPLE', None, []), 100))
        self.assertIn('No ISO', describe((None, None, []), 100))
        self.assertIn('exceeds', describe(('TEMP', 101, []), 100))

    def test_full_is_not_a_verdict(self):
        full = ('CACHE', 100, ['control.img in use'])
        line = describe(full, 100, full, 200)
        self.assertIn('100.0%', line)
        self.assertIn('Verification is separate', line)
        self.assertIn('control.img in use', line)
        self.assertFalse('No growth' in line)
        self.assertFalse('ETA' in line)
        self.assertIn('Incomplete', describe(('CACHE', 10, []), 100))


class StatusTests(unittest.TestCase):
    def test_status_does_not_launch_or_require_a_lab(self):
        main = lab['main']
        with mock.patch.object(sys, 'argv', ['boot-lab', 'status']), \
                mock.patch.object(boot_status, 'show') as show, \
                mock.patch.dict(main.__globals__, run=mock.Mock(side_effect=AssertionError)):
            self.assertEqual(main(), 0)
            show.assert_called_once_with(lab['forge'].DEPOT, lab['LAB'], False)

    def test_existing_download_and_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            depot = folder / 'depot'
            work = folder / 'lab'
            self.assertEqual(boot_status.snapshot(depot, work), (None, None, []))
            self.assertEqual(list(folder.iterdir()), [])
            partial = depot / 'tmpdemo' / boot_status.sources.ISO.filename
            partial.parent.mkdir(parents=True)
            partial.write_bytes(b'partial')
            self.assertEqual(boot_status.snapshot(depot, work), ('TEMP', 7, []))
            (depot / 'tmpother').symlink_to(partial.parent, target_is_directory=True)
            self.assertEqual(boot_status.snapshot(depot, work), ('TEMP', 7, []))
            partial.rename(depot / partial.name)
            self.assertEqual(boot_status.snapshot(depot, work), ('CACHE', 7, []))

    def test_progress_keeps_digest_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            src = boot_status.sources
            item = src.Input('tiny.iso', 2, hashlib.sha256(b'OK').hexdigest())
            target = folder / item.filename
            target.write_bytes(b'OK')
            seen = []
            with mock.patch.object(src.subprocess, 'run') as curl:
                src.download(item, 'https://example.invalid/', folder)
                self.assertIn('--silent', curl.call_args[0][0])
                src.download(item, 'https://example.invalid/', folder, progress=seen.append)
                self.assertNotIn('--silent', curl.call_args[0][0])
                self.assertEqual(seen, [0, 2])
                target.write_bytes(b'NO')
                with self.assertRaises(ValueError):
                    src.download(item, 'https://example.invalid/', folder, progress=seen.append)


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
