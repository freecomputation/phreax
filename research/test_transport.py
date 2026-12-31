"""Linux transport checks. All live observations below are mocked."""

import os
from pathlib import Path
import socket
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / name) for name in ('backend', 'console_core')]

import observations
import transfer
from handoff import COUNT, GOOD, Unavailable, workload


class TransportTests(unittest.TestCase):
    def test_packet_boundaries(self):
        left, right = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        with left, right:
            left.settimeout(2)
            right.settimeout(2)
            for data in workload()[:2]:
                transfer.send(left, data)
                self.assertEqual(transfer.receive(right), data)
            self.assertRaises(Unavailable, transfer.send, left, {'x': 'a' * transfer.LIMIT})
            left.send(b'[]')
            self.assertRaises(Unavailable, transfer.receive, right)
            left.send(b' ' * (transfer.LIMIT + 1))
            self.assertRaises(Unavailable, transfer.receive, right)

    def test_live_stream_uses_one_sample_per_step_and_discards_spanning_sleep(self):
        times = [0]
        awake = [0]
        for n in range(COUNT):
            base = 5 * n + (20 if n > 0 else 0)
            awake.extend([5 * n, 5 * n])
            times.extend([base, base, base + 20, base + 20] if n == 0 else [base] * 4)
        with patch.object(observations, 'boot_time', return_value=20), \
                patch.object(observations, 'observe', return_value=GOOD) as read, \
                patch.object(transfer.time, 'sleep'), \
                patch.object(transfer.time, 'monotonic', side_effect=awake), \
                patch.object(transfer.time, 'clock_gettime', side_effect=times):
            rows = list(transfer.live_rows())
        self.assertEqual(read.call_count, COUNT)
        self.assertTrue(rows[0]['resumed'])
        self.assertEqual(set(rows[0]['facts'].values()), {'unknown'})
        self.assertEqual(rows[-1]['facts'], GOOD)
        self.assertFalse(any(row['resumed'] for row in rows[1:]))

    @unittest.skipIf(os.geteuid() == 0, 'native workers use a regular test account')
    def test_close_and_reap(self):
        with transfer.Process() as participant:
            self.assertEqual(participant.feed(workload()[0])['seq'], 1)
        self.assertEqual(participant.process.returncode, 0)
        with transfer.Process() as participant:
            participant.interrupt()
            self.assertRaises(Unavailable, participant.feed, workload()[0])
        self.assertIsNotNone(participant.process.returncode)

    def test_plan_and_rejected_actions(self):
        for args, code in ((['plan'], 0), (['plan', '--cut', '1'], 2),
                           (['trial', '--cut', '31'], 2), (['observe', '--fault', 'before-cut'], 2),
                           (['install'], 2), (['--system'], 2)):
            result = subprocess.run([sys.executable, '-I', '-B', ROOT / 'backend/transfer.py',
                                     *args], capture_output=True, timeout=15)
            self.assertEqual(result.returncode, code, result.stderr)


if __name__ == '__main__':
    unittest.main()
