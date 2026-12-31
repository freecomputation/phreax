"""Run Trinity's local conversion experiment on two disposable Linux workers."""

import argparse
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time

if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    core = here.parent / 'console_core'
    if not core.is_dir():
        core = here.parent / 'system-console'
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(here), str(core)]

from event_matrix import ORIGINS, current, snapshot
from handoff import COUNT, CUT, FAULTS, WINDOW, Replica, TrialError, Unavailable
from handoff import observation, trial, workload

LIMIT = 4096
TIMEOUT = 5


def send(channel, value):
    data = json.dumps(value, separators=(',', ':'), allow_nan=False).encode('ascii')
    if len(data) > LIMIT or channel.send(data) != len(data):
        raise Unavailable('invalid local packet size')


def receive(channel):
    data = channel.recv(LIMIT + 1)
    if not data or len(data) > LIMIT:
        raise Unavailable('missing or oversized local packet')
    value = json.loads(data.decode('ascii'))
    if not isinstance(value, dict):
        raise Unavailable('invalid local reply')
    return value


def worker():
    """Descriptor zero is one endpoint of a private socket pair."""
    replica = Replica()
    try:
        with socket.fromfd(0, socket.AF_UNIX, socket.SOCK_SEQPACKET) as channel:
            for _ in range(COUNT + 1):
                message = receive(channel)
                if message == {'finish': True}:
                    send(channel, {'closed': True})
                    return 0
                send(channel, replica.feed(message))
    except (Unavailable, OSError, TypeError, ValueError, RecursionError):
        return 2
    return 2


class Process:
    """One request and one reply at a time. Never start an installed service."""

    def __init__(self):
        self.interrupted = False
        self.lost = False
        self.channel, child = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        try:
            self.channel.settimeout(TIMEOUT)
            self.process = subprocess.Popen(
                [sys.executable, '-I', '-B', str(Path(__file__).resolve()), '--worker'],
                stdin=child, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                close_fds=True, env={'PATH': '/usr/bin:/bin', 'LC_ALL': 'C'})
        except BaseException:
            self.channel.close()
            raise
        finally:
            child.close()

    def __enter__(self):
        return self

    def feed(self, row):
        try:
            send(self.channel, row)
            return receive(self.channel)
        except (OSError, ValueError, RecursionError, Unavailable) as error:
            self.lost = True
            raise Unavailable('lost local worker') from error

    def interrupt(self):
        if self.process.poll() is not None:
            raise TrialError('worker exited before intervention')
        self.process.kill()
        if self.process.wait(timeout=TIMEOUT) != -signal.SIGKILL:
            raise TrialError('worker interruption unconfirmed')
        self.interrupted = True

    def __exit__(self, error, *args):
        clean = not (error or self.interrupted or self.lost)
        try:
            if clean and self.feed({'finish': True}) != {'closed': True}:
                raise TrialError('worker did not confirm closure')
        except Unavailable as failure:
            raise TrialError('worker lost during shutdown') from failure
        finally:
            self.channel.close()
            try:
                status = self.process.wait(timeout=TIMEOUT)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=TIMEOUT)
                raise TrialError('worker did not finish on close')
        if clean and status != 0:
            raise TrialError('unexpected worker exit')


def live_rows():
    """Read one stream for all replicas. No application data or journal access."""
    from observations import boot_time, observe

    clock = time.CLOCK_BOOTTIME
    offset = time.clock_gettime(clock) - time.monotonic()
    for number in range(1, COUNT + 1):
        if number > 1:
            time.sleep(5)
        before = time.clock_gettime(clock) - time.monotonic()
        boot = boot_time()
        start = int(time.clock_gettime(clock))
        data = observe()
        end = int(time.clock_gettime(clock))
        after = time.clock_gettime(clock) - time.monotonic()
        interrupted = abs(after - before) >= 1.0
        resumed = interrupted or abs(before - offset) >= 1.0
        offset = after
        row = observation(number, data, boot, start, 60, resumed)
        row['facts'] = snapshot({}) if interrupted else current(row, boot, end)
        yield row


def plan():
    return {'study': 'handoff-01', 'scope': 'disposable decision workers',
            'installed_services_changed': False, 'observations': COUNT,
            'default_cut': CUT, 'replay_limit': WINDOW, 'inputs': ORIGINS,
            'procedure': ['observe once', 'check original against uninterrupted control',
                          'replay the input suffix in the replacement',
                          'compare decision, event, delay and sequence at the cut',
                          'route matching replies and keep the original current',
                          'return to the original on a missing or divergent reply',
                          'verify output coverage and close both workers']}


def run(live, cut, fault, progress=None):
    latency = []
    rows = live_rows() if live else workload()

    def timed():
        for row in rows:
            latency.append(time.monotonic_ns())
            yield row

    def committed(number, owner, rejection):
        latency[-1] = time.monotonic_ns() - latency[-1]
        if progress:
            progress(number, owner, rejection)

    with Process() as original, Process() as replacement:
        report = trial(timed(), original, replacement, cut, fault, committed)
    report.update(study='handoff-01', transport='unix-seqpacket',
                  input='host-observations' if live else 'fixture',
                  installed_services_changed=False, step_ns=latency)
    return report


def display(report):
    if 'procedure' in report:
        print('Trinity   HANDOFF 01   plan only')
        print('Target          ' + report['scope'])
        print('Observations    %d     cut %d     replay at most %d' %
              (report['observations'], report['default_cut'], report['replay_limit']))
        for wire, origin in report['inputs'].items():
            print('  %-20s <- %s' % (wire, origin))
        for i, operation in enumerate(report['procedure'], 1):
            print('%02d   %s' % (i, operation))
        print('Use convert trial for the isolated experiment.')
    else:
        print('Result          %s    %s' % ('PASS' if report['passed'] else 'FAIL',
                                           report['outcome']))
        print('Published       %d of %d    replacement %d' %
              (report['published'], COUNT, report['replacement_outputs']))
        print('Cold restart    %d differing outputs from cut onward' % report['cold_differences'])
        print('Cut step        %.3f ms including replay' %
              (report['step_ns'][report['cut'] - 1] / 1000000))
        if report['rejection']:
            print('Return reason   %s at %d' % (report['rejection']['reason'], report['rejection']['seq']))
    print('Research only. No installed service is replaced.')


def main(argv):
    parser = argparse.ArgumentParser(prog='trinityctl convert', description=__doc__,
                                     allow_abbrev=False)
    parser.add_argument('action', choices=('plan', 'trial', 'observe'), nargs='?', default='plan')
    parser.add_argument('--cut', type=int, help='last original observation, 1 through 30')
    parser.add_argument('--fault', choices=FAULTS, help='intervention in the synthetic trial')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    if args.action == 'plan' and args.cut is not None:
        parser.error('a cut requires trial or observe')
    if args.fault is not None and args.action != 'trial':
        parser.error('fault injection is limited to the synthetic trial')
    cut = CUT if args.cut is None else args.cut
    if not 1 <= cut <= COUNT - 2:
        parser.error('cut must be between 1 and 30')

    def progress(number, owner, rejection):
        if not args.json and (args.action == 'observe' or number in (1, cut, cut + 1, COUNT)
                              or (rejection and rejection['seq'] == number)):
            print('[%02d/%02d]  published by %s' % (number, COUNT, owner), flush=True)

    if args.action == 'plan':
        report = plan()
    else:
        if os.geteuid() == 0 or os.geteuid() != os.getuid() or os.getgid() != os.getegid():
            parser.error('run this experiment under an ordinary login account')
        if not args.json:
            print('Trinity   HANDOFF 01   two disposable workers   ' + args.action, flush=True)
        try:
            report = run(args.action == 'observe', cut, args.fault or 'none', progress)
        except (OSError, ValueError, TrialError, subprocess.SubprocessError) as error:
            message = str(error) if isinstance(error, TrialError) else 'local worker or input unavailable'
            print('HOLD   ' + message, file=sys.stderr)
            return 2
    if args.json:
        print(json.dumps(report, sort_keys=True))
    else:
        display(report)
    return 0 if report.get('passed', True) else 1


if __name__ == '__main__':
    try:
        if sys.argv[1:] == ['--worker']:
            sys.exit(worker())
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(130)
