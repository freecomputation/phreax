"""Checks for the state and routing claims. Run through reproduce.py."""

import unittest

from handoff import COUNT, CUT, FAULTS, WINDOW, Replica, TrialError, Unavailable
from handoff import exercise, fixture, identical, trial, workload
from study01 import MemoryWorker, evaluate


class Refusing(Replica):
    def feed(self, row):
        raise Unavailable('no reply')


class Shifted(Replica):
    def feed(self, row):
        reply = super().feed(row)
        return dict(reply, seq=reply['seq'] + 1)


class ModelTests(unittest.TestCase):
    def test_four_distinguishing_suffixes(self):
        for run in range(1, 5):
            suffix = '1' * run + '0' * (5 - run) + '1' * 14
            left = evaluate(fixture('0' + suffix))[-1]
            right = evaluate(fixture('1' + suffix))[-1]
            self.assertEqual(len(suffix), 19)
            self.assertEqual(left['decision'], right['decision'])
            self.assertEqual(left['event'], right['event'])
            self.assertEqual([left['delay'], right['delay']], [60, 120])

    def test_change_log_omits_stable_polls(self):
        short = evaluate(fixture('1' * 5))
        long = evaluate(fixture('1' * 13))
        self.assertEqual([x for x in short if x['event']], [x for x in long if x['event']])
        self.assertEqual([short[-1]['delay'], long[-1]['delay']], [60, 120])

    def test_reset_and_other_wires(self):
        for change in ('wake', 'expiry', 'boot', 'guardian', 'storage', 'power', 'system', 'kernel'):
            rows = workload()
            if change == 'wake':
                rows[13]['resumed'] = True
            elif change == 'expiry':
                rows[12]['expires'] = rows[13]['at']
            elif change == 'boot':
                for row in rows[13:]:
                    row['boot'] = 2
            else:
                name = 'security-guardian' if change == 'guardian' else change
                rows[13]['facts'][name] = 'unknown'
            baseline = evaluate(rows)
            for cut in (19, 20, 21, 24, 27, 30):
                start = max(0, cut - WINDOW)
                replayed = evaluate(rows[start:])
                self.assertEqual(replayed[cut - start - 1:], baseline[cut - 1:])

    def test_missing_duplicate_overlong_or_invalid_inputs(self):
        rows = workload()
        for broken in (rows[:-1], rows[1:], rows + [rows[-1]], [rows[0]] + rows):
            self.assertRaises(TrialError, exercise, broken, Replica(), Replica())
        for cut in (0, True, COUNT - 1):
            self.assertRaises(ValueError, exercise, rows, Replica(), Replica(), cut)
        for bad in (dict(rows[0], resumed=1), dict(rows[0], facts={}),
                    dict(rows[0], expires=0), dict(rows[0], seq=True)):
            self.assertRaises(ValueError, Replica().feed, bad)
        worker = Replica()
        worker.feed(rows[0])
        self.assertRaises(ValueError, worker.feed, rows[0])

    def test_strict_reply_validation(self):
        ref = evaluate(fixture('1'))[0]
        wrong = dict(ref['decision'], remaining=False)
        for response in (None, {}, dict(ref, seq=True), dict(ref, decision=wrong),
                         dict(ref, delay=31), dict(ref, extra=None)):
            self.assertFalse(identical(response, ref))

    def test_old_path_failure_stops_publication(self):
        for original in (Refusing(), Shifted()):
            log = []
            self.assertRaises(TrialError, exercise, workload(), original, Replica(), CUT,
                              lambda n, owner, issue: log.append(n))
            self.assertEqual(log, [])

    def test_unplanned_failure_is_recorded_as_failure(self):
        for candidate in (Refusing(), Shifted()):
            report = trial(workload(), Replica(), candidate)
            self.assertFalse(report['passed'])
            self.assertEqual(report['replacement_outputs'], 0)
            self.assertEqual(report['published'], COUNT)

    def test_routing_and_replay_bounds(self):
        for fault in FAULTS:
            result = trial(workload(), Replica(), MemoryWorker(), CUT, fault)
            self.assertTrue(result['passed'])
            self.assertEqual(result['replay_replies'], WINDOW - int(fault == 'before-cut'))
            self.assertEqual(result['cold_differences'], 3)
            self.assertEqual([row['seq'] for row in result['trace']], list(range(1, COUNT + 1)))
