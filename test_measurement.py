"""CPU, peak RSS and optional I/O counters use only synthetic process data."""

import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / 'backend'))
from measurement import counters, measure, summary


def process_stat(state='S'):
    fields = [state] + ['0'] * 19
    fields[11:15] = ['10', '5', '11', '4']
    fields[19] = '987'
    return '108 (two ) words) ' + ' '.join(fields)


def point(**changes):
    values = {'pid': 108, 'start': 987, 'invocation': 'sample', 'awake': 10,
              'boot': 50, 'ticks': 30, 'peak_kib': 20480,
              'write_bytes': 4096, 'write_calls': 2}
    values.update(changes)
    return values


class MeasurementTests(unittest.TestCase):
    def test_kernel_fields_and_waited_children(self):
        status = 'VmRSS: 123 kB\nVmHWM:\t20480 kB\n'
        read = counters(process_stat(), status, 'syscw: 2\nwrite_bytes: 4096\nwchar: 42\n')
        self.assertEqual(read, {'start': 987, 'ticks': 30, 'peak_kib': 20480,
                                'write_bytes': 4096, 'write_calls': 2})
        self.assertIsNone(counters(process_stat(), status, '')['write_bytes'])

    def test_invalid_or_unavailable_metrics(self):
        status = 'VmHWM: 2048 kB'
        for stat in ('', '1 (missing)', process_stat('Z'), process_stat().replace('987', '-1')):
            self.assertRaises(ValueError, counters, stat, status, '')
        for invalid in ('', 'VmHWM: 0 kB', 'VmHWM: 42 MB', status + '\n' + status):
            self.assertRaises(ValueError, counters, process_stat(), invalid, '')
        for seconds in (0, 59, 3601):
            self.assertRaises(ValueError, measure, None, seconds)

    def test_strict_limits_and_io_deltas(self):
        report = summary(point(), point(awake=110, boot=150, ticks=105,
                                        write_bytes=8192, write_calls=3), 100)
        self.assertEqual(report['cpu_percent_one_core'], 0.75)
        self.assertEqual(report['write_bytes'], 4096)
        self.assertEqual(report['write_calls'], 1)
        self.assertTrue(report['within_targets'])
        self.assertFalse('pid' in report or 'invocation' in report)
        report = summary(point(), point(awake=110, boot=150, ticks=130, peak_kib=51200,
                                        write_calls=None, write_bytes=0), 100)
        self.assertFalse(report['cpu_under_one_percent'])
        self.assertFalse(report['rss_under_50_mib'])
        self.assertFalse(report['within_targets'])
        self.assertIsNone(report['write_calls'])
        self.assertIsNone(report['write_bytes'])

    def test_reject_restarts_counter_resets_and_sleep(self):
        for changed in ({'pid': 109}, {'invocation': 'another'}, {'start': 999},
                        {'ticks': 29}, {'boot': 151}, {'awake': 10}):
            last = point(awake=110, boot=150)
            last.update(changed)
            self.assertRaises(ValueError, summary, point(), last, 100)
        self.assertRaises(ValueError, summary, point(), point(awake=110, boot=150), 0)


if __name__ == '__main__':
    unittest.main()
