"""Release metadata and rollout exercises never perform network requests."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / 'console_core'))
from release_monitor import describe, rollout, version


def release():
    return {'tag_name': 'v0.10', 'draft': False, 'prerelease': False,
            'html_url': 'https://github.com/freecomputation/trinity/releases/tag/v0.10',
            'assets': [{'name': 'trinity-workstation_0.10_amd64.deb', 'state': 'uploaded'}]}


class MonitorTests(unittest.TestCase):
    def test_listing_grants_no_install_authority(self):
        for installed, state in ((None, 'preview'), ('v0.9', 'newer'),
                                 ('v0.10.0', 'same'), ('v1.0', 'older')):
            result = describe(release(), installed)
            self.assertEqual(result['status'], state)
            self.assertFalse(result['installable'])

    def test_draft_prerelease_or_other_project(self):
        for values in ({'draft': True}, {'prerelease': True}, {'html_url': 'https://example.org'},
                       {'draft': 0}, {'tag_name': 'main'}, {'assets': None}):
            self.assertRaises(ValueError, describe, dict(release(), **values))

    def test_stable_tag_only(self):
        for value in ('0.1', 'v01.2', 'v1.1.2-rc', 'v1.0\n', 'v0.10/other', None):
            self.assertRaises(ValueError, version, value)

    def test_incomplete_asset(self):
        for assets in ([], release()['assets'] * 2, [{'name': 'other'}]):
            self.assertEqual(describe(dict(release(), assets=assets))['status'], 'incomplete')

    def test_rollout_stops_or_expands_one_group(self):
        for status in ('failed', 'unknown'):
            self.assertEqual(rollout(100, 5, status, True, False)['next'], 0)
        self.assertEqual(rollout(100, 5, 'verified', False, False)['next'], 0)
        self.assertEqual(rollout(100, 5, 'verified', True, True)['next'], 0)
        self.assertEqual(rollout(100, 5, 'pending', True, False)['next'], 1)
        self.assertEqual(rollout(100, 5, 'verified', True, False)['next'], 5)
        self.assertEqual(rollout(3, 5, 'verified', True, False)['next'], 3)
        self.assertEqual(rollout(0, 5, 'pending', True, False)['next'], 0)

    def test_reject_invalid_counts_and_ambiguous_switches(self):
        for inputs in ((-1, 1, 'pending', True, False), (1, 0, 'pending', True, False),
                       (1, 1, 'maybe', True, False), (1, 1, 'verified', 1, False)):
            self.assertRaises(ValueError, rollout, *inputs)


if __name__ == '__main__':
    unittest.main()
