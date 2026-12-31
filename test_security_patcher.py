"""Offline Ecne security update inventory tests using synthetic APT records."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / 'console_core'))
from security_patcher import assessment, ecne, package_row, report_lines


class Origin:
    def __init__(self, suite='ecne-security', trusted=True, component='main'):
        self.archive = suite
        self.trusted = trusted
        self.component = component


class Version:
    def __init__(self, value, origins=None):
        self.version = value
        self.origins = [Origin()] if origins is None else origins


class Package:
    def __init__(self):
        self.name = 'sample:amd64'
        self.installed = Version('1', [])
        self.candidate = Version('2')
        self.versions = [self.candidate, self.installed]


def compare(left, right):
    return int(left) - int(right)


class PatchTests(unittest.TestCase):
    def test_review_counts_and_incomplete_evidence(self):
        clear = {'status': 'cached index', 'audit': 'no issues reported',
                 'reboot_marker': False, 'packages': []}
        self.assertFalse(assessment(clear)['review'])
        for field, value in [('status', 'security index unconfirmed'), ('audit', 'review'),
                             ('reboot_marker', True)]:
            changed = clear.copy()
            changed[field] = value
            self.assertTrue(assessment(changed)['review'])
        missing = {'status': 'package evidence unavailable', 'packages': []}
        self.assertTrue(assessment(missing)['review'])
        self.assertIsNone(assessment(missing)['reboot_marker'])
        clear['packages'] = [{'state': status, 'name': 'private'}
                             for status in ('held', 'held', 'deferred', 'available')]
        result = assessment(clear)
        self.assertEqual(result['counts'], {'held': 2, 'deferred': 1, 'available': 1})
        self.assertTrue(result['review'])
        self.assertNotIn('private', str(result))

    def test_identify_ecne(self):
        release = "ID=trisquel\nVERSION_ID='12.0'\nVERSION_CODENAME=ecne\n"
        self.assertTrue(ecne(release))
        self.assertFalse(ecne(release + 'ID=trisquel\n'))
        self.assertFalse(ecne(release.replace('ecne', 'noble')))
        self.assertFalse(ecne(''))

    def test_security_upgrade(self):
        pkg = Package()
        result = package_row(pkg, compare, set())
        self.assertEqual(result, {'name': 'sample:amd64', 'installed': '1',
                                  'security': '2', 'state': 'available'})
        self.assertEqual(package_row(pkg, compare, {'sample'})['state'], 'held')

    def test_ignored_versions(self):
        pkg = Package()
        for origins in ([], [Origin('ecne-updates')], [Origin(component='other')]):
            pkg.candidate.origins = origins
            self.assertTrue(package_row(pkg, compare, set()) is None)
        pkg.installed = None
        self.assertTrue(package_row(pkg, compare, set()) is None)

    def test_lower_or_equal_package_never_selected(self):
        pkg = Package()
        pkg.installed = Version('2')
        self.assertTrue(package_row(pkg, compare, set()) is None)
        pkg.installed = Version('10')
        self.assertTrue(package_row(pkg, compare, set()) is None)

    def test_candidate_differs_from_security_version(self):
        pkg = Package()
        for candidate, status in ((None, 'no candidate'), (Version('3'), 'newer candidate'),
                                  (Version('1'), 'deferred')):
            pkg.candidate = candidate
            self.assertEqual(package_row(pkg, compare, set())['state'], status)

    def test_unconfirmed_origin_is_reported(self):
        pkg = Package()
        pkg.versions.append(Version('10', [Origin(trusted=False)]))
        self.assertEqual(package_row(pkg, compare, set())['state'], 'unconfirmed')

    def test_no_raw_control_codes_or_empty_all_clear(self):
        pkg = Package()
        pkg.name = 'bad\nname'
        self.assertRaises(ValueError, package_row, pkg, compare, set())
        output = list(report_lines({'status': 'package evidence unavailable', 'packages': []}))
        self.assertTrue('unavailable' in output[0])
        self.assertTrue('Refresh' in output[1])


if __name__ == '__main__':
    unittest.main()
