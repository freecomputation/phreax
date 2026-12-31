"""Measure the managed Linux coordinator over a bounded, uninterrupted interval."""

import os
from pathlib import Path
import time


def counters(stat_text, status_text, io_text):
    # Field 2 (comm) can contain spaces and closing parentheses. Start at state.
    _, separator, tail = stat_text.rpartition(') ')
    fields = tail.split()
    if not separator or len(fields) < 20 or fields[0] in ('Z', 'X'):
        raise ValueError('no running coordinator process')
    numbers = [int(fields[index]) for index in (11, 12, 13, 14, 19)]
    if min(numbers) < 0:
        raise ValueError('invalid process counters')
    status = [line.split() for line in status_text.splitlines() if line.startswith('VmHWM:')]
    if len(status) != 1 or len(status[0]) != 3 or status[0][2] != 'kB':
        raise ValueError('peak resident memory unavailable')
    peak = int(status[0][1])
    if peak <= 0:
        raise ValueError('invalid resident memory')
    writes = {}
    for line in io_text.splitlines():
        key, _, value = line.partition(':')
        if key in ('write_bytes', 'syscw') and value.strip().isdigit():
            writes[key] = int(value)
    return {'start': numbers[4], 'ticks': sum(numbers[:4]), 'peak_kib': peak,
            'write_bytes': writes.get('write_bytes'), 'write_calls': writes.get('syscw')}


def reading(service):
    before = service.status()
    if before['state'] != 'running':
        raise ValueError('measurement requires a running managed coordinator')
    proc = Path('/proc') / str(before['pid'])
    try:
        io_text = (proc / 'io').read_text('ascii')
    except OSError:
        io_text = ''
    values = counters((proc / 'stat').read_text('ascii'), (proc / 'status').read_text('ascii'), io_text)
    values.update(pid=before['pid'], invocation=before['invocation'],
                  awake=time.monotonic(), boot=time.clock_gettime(time.CLOCK_BOOTTIME))
    return values


def summary(first, last, ticks_per_second):
    if any(first[key] != last[key] for key in ('pid', 'start', 'invocation')):
        raise ValueError('the coordinator restarted during measurement')
    seconds = last['awake'] - first['awake']
    ticks = last['ticks'] - first['ticks']
    if seconds <= 0 or ticks < 0 or ticks_per_second <= 0:
        raise ValueError('invalid measurement interval')
    if abs(last['boot'] - first['boot'] - seconds) >= 1.0:
        raise ValueError('measurement crossed a suspend. Repeat while awake')
    percent = 100.0 * ticks / ticks_per_second / seconds
    peak = max(first['peak_kib'], last['peak_kib'])
    report = {'elapsed_seconds': round(seconds, 3), 'cpu_percent_one_core': round(percent, 5),
              'peak_rss_kib': peak, 'cpu_under_one_percent': percent < 1.0,
              'rss_under_50_mib': peak < 50 * 1024}
    for key in ('write_bytes', 'write_calls'):
        a, b = first[key], last[key]
        report[key] = b - a if a is not None and b is not None and b >= a else None
    report['within_targets'] = report['cpu_under_one_percent'] and report['rss_under_50_mib']
    return report


def measure(service, seconds):
    if not 60 <= seconds <= 3600:
        raise ValueError('use a measurement interval between 60 and 3600 seconds')
    first = reading(service)
    time.sleep(seconds)
    return summary(first, reading(service), os.sysconf('SC_CLK_TCK'))
