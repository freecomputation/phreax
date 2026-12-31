"""An exhaustive finite-state check on the binary memory subalphabet."""

from handoff import WINDOW, Replica, TrialError, fixture


def state(engine):
    """Normalize only fields irrelevant to the next fixed-policy binary step."""
    tail = tuple(engine.recent[-7:])
    remaining = engine.previous['remaining'] if engine.previous else -1
    progress = engine.clear if engine.needs_confirmation else 0
    return tail, remaining, engine.needs_confirmation, progress, min(12, engine.quiet)


def advance(word):
    machine = Replica()
    for row in fixture(word):
        reply = machine.feed(row)
    decision = reply['decision']
    output = (decision['mode'], decision['remaining'], reply['event'], reply['delay'])
    return state(machine.engine), output


def graph():
    """Reachability by shortest representative, with no saved Python objects."""
    numbers = {state(Replica().engine): 0}
    representatives = ['']
    edges = []
    while len(edges) < len(representatives):
        word = representatives[len(edges)]
        row = []
        for bit in ('0', '1'):
            successor, result = advance(word + bit)
            if successor not in numbers:
                numbers[successor] = len(numbers)
                representatives.append(word + bit)
            row.append((numbers[successor], result))
        edges.append(row)
    return edges


def certificate():
    """Propagate sets of possible states for every common suffix in parallel."""
    edges = graph()
    pending = {tuple(range(len(edges))): 1}
    curve = []
    for length in range(1, WINDOW + 1):
        following = {}
        ambiguous = 0
        for group, multiplicity in pending.items():
            for bit in (0, 1):
                reach = set()
                visible = set()
                for origin in group:
                    successor, output = edges[origin][bit]
                    reach.add(successor)
                    visible.add(output)
                if len(visible) > 1:
                    ambiguous += multiplicity
                if len(reach) > 1:
                    key = tuple(sorted(reach))
                    following[key] = following.get(key, 0) + multiplicity
        curve.append([length, 2 ** length, ambiguous, sum(following.values())])
        pending = following
    if curve[-1][2:] != [0, 0] or curve[-2][2] == 0:
        raise TrialError('proposed synchronization bound changed')
    return {'reachable_states': len(edges), 'columns': ['length', 'suffixes',
            'different_last_outputs', 'different_successor_states'], 'rows': curve}
