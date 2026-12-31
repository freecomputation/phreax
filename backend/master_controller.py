"""One local control surface for the Trinity backend."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from coordinator import sample
from decision_engine import MESSAGES, decide, kernel_state
from event_matrix import ORIGINS, pattern
from fault_tester import explain
from lifecycle import ACTIONS, Service, public_state
from measurement import measure
from recovery import history, inspect_history, repair
from tuning import unique
from wires import connections

COMMANDS = {
    'convert': 'plan or run a disposable live handoff experiment',
    'status': 'show a fresh snapshot and the managed service state',
    'health': 'check the service, journal and current conditions',
    'inspect': 'trace the six observations and explain current holds',
    'simulate': 'step through a backend scenario offline',
    'history': 'explain recent changes in the private journal',
    'event-matrix': 'summarize observed boots and signal origins',
    'ready': 'test one current sample without writing',
    'wait': 'wait for consecutive usable observations',
    'replay': 'replay newline-delimited observations from standard input',
    'fault-test': 'test disconnected and expired wires offline',
    'repair': 'preview recovery of the private coordinator journal',
    'security-patcher': 'review cached security updates on Ecne',
    'release-monitor': 'request public release metadata online',
    'kernel': 'show the Linux-libre control and trial status',
    'measure': 'measure the managed coordinator on this machine',
    'init': 'enable and start the service for this user',
    'start': 'start the initialized service',
    'stop': 'stop the service until started or the next login',
    'restart': 'restart the initialized service',
    'remove': 'stop and unlink this service, preserving history',
}
CONSOLE = ('simulate', 'fault-test', 'security-patcher', 'release-monitor')
COORDINATOR = ('event-matrix', 'ready', 'wait', 'replay')


def runtime(directory):
    if directory.name == 'bin':
        return directory.parent / 'lib/trinity/system-console'
    return directory / 'console_core'


def kernel_report(directory, expected, fallback):
    path = runtime(directory) / 'catalog.json'
    info = json.loads(path.read_text('utf-8'), object_pairs_hook=unique)['system-kernel']
    release = os.uname().release
    return {'control': info['control'], 'reference': info['reference'],
            'release': info['release'], 'release_matches': release == info['release'],
            'study_target': info['study_target'], 'verified_archive': info['verified_archive'],
            'candidate': info['candidate'], 'first_version': info['first_version'],
            'revision': info['revision'], 'trial': kernel_state(release, expected, fallback)}


def assessment(service, journal, facts, security=None):
    current = decide(facts)
    checks = {
        'service': service['state'] == 'running',
        'login': service.get('enabled') is True,
        'unit_current': service.get('reload') is False,
        'journal': journal['state'] == 'valid' and journal['records'] > 0,
        'conditions': current['optional_work'] == 'allow',
    }
    if security is not None:
        checks['packages'] = not security['review']
    return {'service': public_state(service), 'journal': journal, 'sample': current,
            'checks': checks, 'checks_passed': all(checks.values()), 'security': security}


def live(directory, service, args):
    security = None
    if getattr(args, 'security', False):
        import security_patcher
        security = security_patcher.assessment(security_patcher.scan())
    state = service.status()
    status, rows = inspect_history()
    _, facts = sample(args)
    result = assessment(state, status, facts, security)
    if args.command == 'inspect':
        health = {key: 'unknown' if value == 'unknown' else 'current'
                  for key, value in facts.items()}
        result.update(wires=connections(facts, health, result['sample']),
                      origins=ORIGINS, contributors=explain(facts)['contributors'],
                      patterns=pattern(rows),
                      kernel=kernel_report(directory, args.expected, args.fallback))
    return result


def run(directory, service, args):
    command = args.command
    if command in ACTIONS:
        return {'service': service.change(command)}, 0
    if command in ('status', 'health', 'inspect'):
        report = live(directory, service, args)
        return report, int(command == 'health' and not report['checks_passed'])
    if command == 'history':
        report = history(args.limit)
        return report, int(report['journal']['state'] not in ('empty', 'valid'))
    if command == 'repair':
        report = repair(args.apply)
        return report, int(report['action'] in ('hold', 'busy', 'recheck'))
    if command == 'kernel':
        report = kernel_report(directory, args.expected, args.fallback)
        return report, int(report['trial'] not in ('untracked', 'expected'))
    if command == 'measure':
        if not args.json:
            print('Sampling the coordinator for %d seconds. Keep the machine awake.' %
                  args.seconds, flush=True)
        report = measure(service, args.seconds)
        return report, int(not report['within_targets'])
    raise ValueError('unsupported command')


def render(command, report):
    if 'service' in report:
        managed = report['service']
        print('User service    ' + managed['state'])
        if 'enabled' in managed:
            print('Start at login  ' + ('enabled' if managed['enabled'] else 'disabled'))
        if managed.get('reload'):
            print('Unit changed    review the installation before restarting')
    if 'journal' in report:
        journal = report['journal']
        print('History         %s   %d records' % (journal['state'], journal['records']))
        if journal['quarantine']:
            print('A damaged generation is preserved. Further automatic recovery is blocked.')
    if command in ('status', 'inspect', 'health'):
        sample_now = report['sample']
        print('Current sample  %s   optional work %s' %
              (sample_now['mode'], sample_now['optional_work']))
        for reason in sample_now['reasons']:
            print('  ' + MESSAGES[reason])
        for wire in report.get('wires', []):
            print('  %-19s -> %-19s %-18s %-12s %s' % tuple(wire))
        if report['security'] is not None:
            security = report['security']
            print('Ecne packages   %s   %d candidates   audit %s' %
                  (security['source'], security['candidates'], security['audit']))
            print('Restart marker  ' + {True: 'present', False: 'absent', None: 'unknown'}[
                security['reboot_marker']])
            print('Cached package metadata can be old. Review with security-patcher.')
        if command == 'health':
            failed = [name for name, passed in report['checks'].items() if not passed]
            print('Check failed    ' + ', '.join(failed) if failed else 'Requested checks passed.')
    if command == 'history':
        for event in report['events']:
            reasons = ', '.join(event['reasons']) or 'no holds'
            print('%s   %-9s %-11s %s' % (event['time'], event['event'], event['mode'], reasons))
    if command == 'repair':
        print('Self-repair     ' + report['action'])
        if report['applied']:
            print('Restored the previous generation and checked the result.')
        elif report['action'] == 'restore-previous':
            print('Preview only. Use repair --apply to request a checked restoration.')
        elif report['action'] == 'busy':
            print('A writer owns this history. The session checks its own journal.')
    if command in ('kernel', 'inspect'):
        info = report['kernel'] if command == 'inspect' else report
        print('Kernel control  %s   %s   release name %s' %
              (info['control'], info['release'], 'matches' if info['release_matches'] else 'differs'))
        print('Upstream study  %s   archive %s   trial %s' %
              (info['study_target'], 'verified' if info['verified_archive'] else 'pending', info['trial']))
        print('Local kernel    ' + (info['candidate'] or 'no candidate'))
    if command == 'measure':
        print('Interval        %.3f seconds' % report['elapsed_seconds'])
        print('One CPU         %.5f%%' % report['cpu_percent_one_core'])
        print('Peak RSS        %d KiB' % report['peak_rss_kib'])
        for label, key in (('Write calls', 'write_calls'), ('Write bytes', 'write_bytes')):
            print('%-16s%s' % (label, report[key] if report[key] is not None else 'unavailable'))
        print('Both targets met.' if report['within_targets'] else 'Performance target missed.')


def dispatch(directory, argv):
    command = argv[0]
    if command == 'convert':
        from transfer import main as convert
        return convert(argv[1:])
    if command in CONSOLE or command in COORDINATOR:
        name = 'system-console' if command in CONSOLE else 'system-coordinator'
        path = directory / name
        if path.is_symlink() or not path.is_file():
            raise ValueError('missing backend command')
        os.execv(sys.executable, [sys.executable, '-I', '-B', str(path), *argv])
    parser = argparse.ArgumentParser(prog=Path(sys.argv[0]).name + ' ' + command,
                                     description=COMMANDS[command], allow_abbrev=False)
    parser.add_argument('--json', action='store_true')
    parser.set_defaults(command=command, interval=30)
    if command in ('status', 'health', 'inspect', 'kernel'):
        parser.add_argument('--expected', help='expected kernel release for this check')
        parser.add_argument('--fallback', help='fallback release for this check')
    if command == 'health':
        parser.add_argument('--security', action='store_true', help='include cached Ecne package checks')
    if command == 'history':
        parser.add_argument('--limit', type=int, default=10, help='return 1 to 32 events')
    if command == 'repair':
        parser.add_argument('--apply', action='store_true', help='restore one eligible previous generation')
    if command == 'measure':
        parser.add_argument('--seconds', type=int, default=60, help='60 to 3600 awake seconds')
    args = parser.parse_args(argv[1:])
    if hasattr(args, 'expected'):
        kernel_state('validate', args.expected, args.fallback)
    report, code = run(directory, Service(directory), args)
    if args.json:
        print(json.dumps(report, sort_keys=True))
    else:
        render(command, report)
    return code


def main(directory, argv):
    try:
        return dispatch(directory, argv)
    except KeyboardInterrupt:
        return 130
    except (ImportError, OSError, KeyError, TypeError, ValueError, RuntimeError,
            subprocess.SubprocessError) as error:
        message = 'backend data or a local service is unavailable'
        if type(error) is ValueError and len(str(error)) <= 120:
            message = str(error)
        print('Trinity    ' + message, file=sys.stderr)
        return 2
