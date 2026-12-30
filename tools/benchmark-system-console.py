#!/usr/bin/python3 -I
"""Measure local simulation costs. No package scan, terminal, network or live changes."""

import json
from pathlib import Path
import resource
import statistics
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'console_core'))
from layout import layout
from playback import Debugger
from rehearsal import simulate
from wires import injection


def measure(operation, count):
    samples = []
    for _ in range(25):
        start = time.perf_counter_ns()
        for i in range(count):
            operation(i)
        samples.append((time.perf_counter_ns() - start) / (count * 1000))
    return {'median_us': round(statistics.median(samples), 2),
            'p95_us': round(sorted(samples)[23], 2)}


def benchmark():
    view = Debugger('kernel-trial')
    fault = injection('security-guardian', 21, 'disconnected')
    return {
        'cursor': measure(lambda i: view.move(i % len(view.steps)), 1000),
        'layout_80x24': measure(lambda i: layout(view, 80, 24), 100),
        'layout_128x40': measure(lambda i: layout(view, 128, 40), 100),
        'simulate': measure(lambda i: simulate('kernel-trial'), 10),
        'change_wire': measure(lambda i: simulate('kernel-trial', fault), 10),
        'peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }


if __name__ == '__main__':
    print(json.dumps(benchmark(), indent=2, sort_keys=True))
