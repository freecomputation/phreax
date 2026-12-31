"""An observational counterexample for the Ship of Theseus protocol.

One synthetic tick is a unit of the model. No timings or host identities
in this file describe a physical machine.
"""

import json


STAGES = ('libraries', 'services', 'drivers', 'linux', 'mach-hurd', 'king', 'remainder')
COUNT = 32
BUDGET = 3


class Work:
    """Two live integers updated by addition alone."""

    def __init__(self):
        self.square = 0
        self.total = 0

    def accept(self, n):
        self.square += 2 * n - 1
        self.total += self.square
        return [self.square, self.total]


def expected(n):
    # Independent closed forms for the responses to challenges 1 through n.
    return [n * n, n * (n + 1) * (2 * n + 1) // 6]


def generate(restart=False):
    work = Work()
    generation = 1
    visible = []
    history = []
    retired = []
    for n in range(1, COUNT + 1):
        if n > 1 and (n - 1) % 4 == 0:
            stage = STAGES[(n - 1) // 4 - 1]
            retired.append([n - 1, stage])
            if restart:
                work = Work()
                generation += 1
                for earlier in range(1, n):
                    work.accept(earlier)
        visible.append([n, 2 * n] + work.accept(n))
        history.append([n, 'machine-A', generation])
    return visible, history, retired


def external(rows):
    # A complete observer log is part of this model's assumptions.
    if len(rows) != COUNT:
        return 'coverage'
    previous = 0
    for n, row in enumerate(rows, 1):
        if (not isinstance(row, list) or len(row) != 4 or
                any(type(x) is not int for x in row)):
            return 'format'
        if row[0] != n:
            return 'sequence'
        if row[2:] != expected(n):
            return 'value'
        if not 0 < row[1] - previous <= BUDGET:
            return 'gap'
        previous = row[1]
    return 'matches'


def assess(rows, history, retired):
    reason = external(rows)
    if reason != 'matches':
        return 'contradicted', reason
    # The simulator supplies privileged facts that the external log lacks.
    # A real experiment would have to establish their provenance separately.
    incomplete = history is None or retired is None
    for n, record in enumerate(history or [], 1):
        if record is None:
            incomplete = True
            continue
        if record != [n, 'machine-A', 1]:
            return 'contradicted', 'lineage'
    if len(history or []) != COUNT:
        incomplete = True
    plan = [[4 * n, name] for n, name in enumerate(STAGES, 1)]
    if retired is not None and retired != plan[:len(retired)]:
        return 'contradicted', 'inventory'
    if incomplete or len(retired or []) != len(plan):
        return 'inconclusive', 'incomplete'
    return 'consistent', 'model-only'


def experiment():
    visible, history, retired = generate()
    replay, changed, again = generate(True)
    if visible != replay or retired != again or changed == history:
        raise ValueError('control did not reproduce the external stream')
    cases = []

    def check(label, rows, origin, receipt, status, reason):
        result = assess(rows, origin, receipt)
        if result != (status, reason):
            raise ValueError('unexpected classification for ' + label)
        cases.append([label, external(rows)] + list(result))

    check('continuous', visible, history, retired, 'consistent', 'model-only')
    check('restarted', replay, changed, again, 'contradicted', 'lineage')
    check('outputs-only', visible, None, None, 'inconclusive', 'incomplete')
    check('unretired', visible, history, retired[:-1], 'inconclusive', 'incomplete')
    check('reordered', visible, history, retired[::-1], 'contradicted', 'inventory')
    partial = history[:]
    partial[12] = None
    check('no-witness', visible, partial, retired, 'inconclusive', 'incomplete')
    migrated = history[:]
    migrated[12] = [13, 'machine-B', 1]
    check('remote', visible, migrated, retired, 'contradicted', 'lineage')
    check('dropped', visible[:-1], history, retired, 'contradicted', 'coverage')
    for name, field, delta, reason in (('duplicate', 0, -1, 'sequence'),
                                       ('wrong-sum', 3, 1, 'value'),
                                       ('slow', 1, 2, 'gap'),
                                       ('reversed-clock', 1, -3, 'gap')):
        altered = [row[:] for row in visible]
        affected = altered[12:] if field == 1 else altered[12:13]
        for row in affected:
            row[field] += delta
        check(name, altered, history, retired, 'contradicted', reason)
    return {'study': 'identity-01', 'units': 'synthetic ticks',
            'max_gap': BUDGET, 'identical_outputs': True,
            'columns': ['case', 'external', 'joint', 'reason'], 'cases': cases,
            'shared_trace': visible, 'continuous_history': history,
            'replay_history': changed, 'retirement_plan': retired}


if __name__ == '__main__':
    print(json.dumps(experiment(), sort_keys=True, separators=(',', ':')))
