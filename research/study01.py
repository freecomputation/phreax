"""Deterministic observations for The Living System, study 01. No OS access."""

from handoff import COUNT, CUT, FAULTS, WINDOW, Replica, TrialError
from handoff import fixture, identical, trial, workload


class MemoryWorker(Replica):
    """The in-memory intervention never launches or signals a process."""

    def __init__(self):
        super().__init__()
        self.closed = False

    def interrupt(self):
        self.closed = True

    def feed(self, row):
        if self.closed:
            raise TrialError('a discarded worker was reused')
        return super().feed(row)


def evaluate(rows):
    engine = Replica()
    return [engine.feed(row) for row in rows]


def witness():
    suffix = '11110' + '1' * 14
    left = evaluate(fixture('0' + suffix))
    right = evaluate(fixture('1' + suffix))
    columns = ['seq', 'memory_a', 'memory_b', 'remaining_a', 'remaining_b',
               'event_a', 'event_b', 'delay_a', 'delay_b']
    rows = []
    for a, b in zip(left, right):
        x, y = a['decision'], b['decision']
        rows.append([a['seq'], x['facts']['memory'], y['facts']['memory'],
                     x['remaining'], y['remaining'], a['event'], b['event'],
                     a['delay'], b['delay']])
    if (left[-1]['decision'] != right[-1]['decision'] or
            left[-1]['event'] != right[-1]['event'] or
            [left[-1]['delay'], right[-1]['delay']] != [60, 120]):
        raise TrialError('distinguishing pair changed')
    return {'common_suffix': suffix, 'columns': columns, 'rows': rows}


def census():
    """Cross every eight-bit prefix with a fixed 19-frame challenge."""
    suffix = '11110' + '1' * 14
    answers = []
    for index in range(256):
        prefix = bin(index)[2:].zfill(8)
        rows = fixture(prefix + suffix)
        reference = evaluate(rows)[-1]
        narrow = evaluate(rows[-19:])[-1]
        proposed = evaluate(rows[-WINDOW:])[-1]
        answers.append([prefix, reference['delay'], narrow['delay'], proposed['delay'],
                        int(not identical(narrow, reference)),
                        int(not identical(proposed, reference))])
    return {'columns': ['prefix', 'control_delay', 'width19_delay', 'width20_delay',
                        'width19_difference', 'width20_difference'],
            'rows': answers, 'mismatches_19': sum(a[4] for a in answers),
            'mismatches_20': sum(a[5] for a in answers)}


def campaign():
    """Run every eligible cut with and without the three interventions."""
    rows = workload()
    reference = evaluate(rows)
    records = []
    examples = {}
    for cut in range(1, COUNT - 1):
        for fault in FAULTS:
            result = trial(rows, MemoryWorker(), MemoryWorker(), cut, fault)
            if not result['passed'] or len(result['trace']) != COUNT:
                raise TrialError('intervention did not have the specified outcome')
            cold = evaluate(rows[cut - 1:])
            differences = sum(a != b for a, b in zip(reference[cut - 1:], cold))
            if result['cold_differences'] != differences:
                raise TrialError('cold control count changed')
            owners = []
            for n, (actual, expected) in enumerate(zip(result['trace'], reference), 1):
                changed = n > cut and (fault == 'none' or
                                       (fault in ('after-cut', 'wrong-delay') and n == cut + 1))
                owner = 'replacement' if changed else 'original'
                if actual != {'seq': n, 'owner': owner, 'event': expected['event'],
                              'mode': expected['decision']['mode'], 'delay': expected['delay']}:
                    raise TrialError('unexpected publication or route')
                owners.append('B' if changed else 'A')
            records.append([cut, fault, result['outcome'], result['replay_replies'],
                            differences, ''.join(owners)])
            if cut == CUT:
                examples[fault] = result['rejection']
    return {'columns': ['cut', 'fault', 'outcome', 'replay_replies', 'cold_differences', 'owners'],
            'rows': records, 'default_rejections': examples,
            'trials': len(records), 'publications': len(records) * COUNT}


def evidence():
    pair = witness()
    width = census()
    trials = campaign()
    if (width['mismatches_19'], width['mismatches_20'], trials['trials']) != (128, 0, 120):
        raise TrialError('study did not reproduce the specified expectations')
    return {'format': 1, 'study': 'handoff-01', 'execution': 'in-memory',
            'witness': pair, 'census': width, 'campaign': trials}
