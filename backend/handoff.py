"""A bounded, serial handoff experiment for the fixed-policy decision engine."""

from decision_engine import DecisionEngine
from event_matrix import FIELDS, frame


WINDOW = 20
COUNT = 32
CUT = 24
FAULTS = ('none', 'before-cut', 'after-cut', 'wrong-delay')
GOOD = {'system': 'running', 'power': 'external', 'storage': 'available',
        'security-guardian': 'monitoring', 'kernel': 'untracked', 'memory': 'available'}


class TrialError(Exception):
    """The trial cannot establish an uninterrupted output stream."""


class Unavailable(Exception):
    """A disposable worker failed to provide a usable reply."""


def observation(seq, facts, boot, at, lifetime, resumed=False):
    if type(seq) is not int or seq < 1 or type(resumed) is not bool:
        raise ValueError('invalid sequence number or wake marker')
    row = frame(facts, boot, at, lifetime)
    row.update(seq=seq, resumed=resumed)
    return row


def fixture(bits):
    """Each bit is a complete frame. Only memory changes between frames."""
    if not bits or set(bits) - {'0', '1'}:
        raise ValueError('expected a nonempty binary memory trace')
    return [observation(i, dict(GOOD, memory='available' if bit == '1' else 'low'),
                        1, (i - 1) * 5, 60)
            for i, bit in enumerate(bits, 1)]


def workload():
    # The last 20 inputs at the default cut expose a delay error at width 19.
    return fixture('1111' + '0' + '11110' + '1' * 14 + '11011110')


class Replica:
    """The replacement reconstructs state through the ordinary step interface."""

    def __init__(self):
        self.engine = DecisionEngine(interval=30, confirm_start=False)
        self.last = None

    def feed(self, row):
        if (not isinstance(row, dict) or
                set(row) != {'seq', 'facts', 'boot', 'at', 'expires', 'resumed'} or
                not isinstance(row['facts'], dict) or set(row['facts']) != set(FIELDS) or
                type(row['expires']) is not int or type(row['at']) is not int):
            raise ValueError('invalid input frame')
        item = observation(row['seq'], row['facts'], row['boot'], row['at'],
                           row['expires'] - row['at'], row['resumed'])
        if self.last is not None and item['seq'] != self.last + 1:
            raise ValueError('nonconsecutive input')
        result, event = self.engine.step(item['facts'], item['boot'], item['at'],
                                         item['expires'], resumed=item['resumed'])
        self.last = item['seq']
        return {'seq': self.last, 'decision': result, 'event': event,
                'delay': self.engine.delay()}


def identical(reply, reference):
    """Reject missing fields, extra fields and boolean substitutes for integers."""
    return (isinstance(reply, dict) and reply == reference and
            type(reply['seq']) is int and type(reply['delay']) is int and
            type(reply['decision']['remaining']) is int)


def forward(worker, row):
    try:
        return worker.feed(row)
    except (Unavailable, ValueError) as error:
        raise TrialError('original worker unavailable') from error


def exercise(rows, original, replacement, cut=CUT, progress=None):
    """Only this loop publishes. A shadow worker cannot commit an observation."""
    if type(cut) is not int or not 1 <= cut <= COUNT - 2:
        raise ValueError('cut must leave at least two observations')
    control = Replica()
    cold = Replica()
    buffer = []
    trace = []
    replays = 0
    changes = 0
    rejection = None
    owner = 'original'
    for number, row in enumerate(rows, 1):
        if (number > COUNT or not isinstance(row, dict) or row.get('seq') != number):
            raise TrialError('missing, repeated or extra observation')
        expected = control.feed(row)
        baseline = forward(original, row)
        if not identical(baseline, expected):
            raise TrialError('original worker disagrees with control')
        selected = baseline
        if number <= cut:
            buffer = (buffer + [row])[-WINDOW:]
        if number >= cut:
            if not identical(cold.feed(row), expected):
                changes += 1
            if rejection is None:
                try:
                    if number == cut:
                        for prior in buffer:
                            reply = replacement.feed(prior)
                            replays += 1
                    else:
                        reply = replacement.feed(row)
                    if not identical(reply, expected):
                        rejection = {'seq': number, 'reason': 'mismatch'}
                    elif number > cut:
                        selected = reply
                        owner = 'replacement'
                except (Unavailable, ValueError):
                    rejection = {'seq': number, 'reason': 'unavailable'}
                if rejection:
                    owner = 'original'
        if selected['seq'] != len(trace) + 1 or not identical(selected, expected):
            raise TrialError('publication would break continuity')
        trace.append({'seq': number, 'owner': owner, 'event': selected['event'],
                      'mode': selected['decision']['mode'], 'delay': selected['delay']})
        if progress:
            progress(number, owner, rejection)
    if len(trace) != COUNT:
        raise TrialError('incomplete observation stream')
    delivered = sum(row['owner'] == 'replacement' for row in trace)
    outcome = 'transferred' if not rejection else ('returned' if delivered else 'retained')
    return {'cut': cut, 'window': WINDOW, 'published': len(trace),
            'replacement_outputs': delivered, 'replay_replies': replays,
            'cold_differences': changes, 'rejection': rejection, 'outcome': outcome,
            'trace': trace}


class Intervention:
    """Apply one declared intervention to the disposable replacement only."""

    def __init__(self, worker, cut, fault):
        if fault not in FAULTS:
            raise ValueError('unknown intervention')
        self.worker = worker
        self.at = cut if fault == 'before-cut' else cut + 2
        self.fault = fault
        self.fired = False

    def feed(self, row):
        if row['seq'] == self.at and self.fault != 'none':
            self.fired = True
            if self.fault == 'wrong-delay':
                reply = self.worker.feed(row)
                return dict(reply, delay=reply['delay'] + 1)
            self.worker.interrupt()
            raise Unavailable('replacement interrupted')
        return self.worker.feed(row)


def trial(rows, original, replacement, cut=CUT, fault='none', progress=None):
    probe = Intervention(replacement, cut, fault)
    report = exercise(rows, original, probe, cut, progress)
    expected = {'none': 'transferred', 'before-cut': 'retained',
                'after-cut': 'returned', 'wrong-delay': 'returned'}[fault]
    rejection = report['rejection']
    reason = 'mismatch' if fault == 'wrong-delay' else 'unavailable'
    expected_error = None if fault == 'none' else {'seq': probe.at, 'reason': reason}
    routed = COUNT - cut if fault == 'none' else int(fault != 'before-cut')
    report.update(fault=fault, passed=(report['outcome'] == expected and
                  rejection == expected_error and probe.fired == (fault != 'none') and
                  report['replacement_outputs'] == routed))
    return report
