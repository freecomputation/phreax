"""Compare study 01 to its frozen evidence. Native workers are opt-in."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / name) for name in ('research', 'backend', 'console_core')]

from finite import certificate
from identity import experiment
from handoff import COUNT, CUT, FAULTS, TrialError
from study01 import evidence
from test_model import ModelTests


def regenerate():
    data = evidence()
    data['certificate'] = certificate()
    encoded = json.dumps(data, sort_keys=True, separators=(',', ':')) + '\n'
    frozen = (ROOT / 'research/evidence.json').read_bytes()
    if encoded.encode('ascii') != frozen:
        raise TrialError('model output differs from research/evidence.json')
    counterexample = json.dumps(experiment(), sort_keys=True, separators=(',', ':')) + '\n'
    reference = (ROOT / 'research/identity.json').read_bytes()
    if counterexample.encode('ascii') != reference:
        raise TrialError('identity control differs from research/identity.json')
    return data, hashlib.sha256(frozen).hexdigest(), hashlib.sha256(reference).hexdigest()


def validate_native(report, data):
    fault = report['fault']
    records = data['campaign']['rows']
    expected = next(row for row in records if row[:2] == [CUT, fault])
    owners = ''.join({'original': 'A', 'replacement': 'B'}[row['owner']]
                     for row in report['trace'])
    actual = [CUT, fault, report['outcome'], report['replay_replies'],
              report['cold_differences'], owners]
    if (not report['passed'] or actual != expected or report['cut'] != CUT
            or report['published'] != COUNT or len(report['step_ns']) != COUNT
            or any(type(n) is not int or n < 0 for n in report['step_ns'])
            or report['rejection'] != data['campaign']['default_rejections'][fault]):
        raise TrialError('native report differs from the model')


def native_runs(data, verbose):
    from transfer import run
    if (sys.platform != 'linux' or os.geteuid() == 0 or os.getuid() != os.geteuid()
            or os.getgid() != os.getegid()):
        raise TrialError('use an ordinary GNU/Linux account for native trials')
    results = []
    for fault in FAULTS:
        if verbose:
            print('Native intervention    ' + fault, flush=True)
        report = run(False, CUT, fault)
        validate_native(report, data)
        results.append(report)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--native', action='store_true', help='also run two disposable Linux workers')
    parser.add_argument('--json', action='store_true', help='include native traces when requested')
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ModelTests)
    result = unittest.TextTestRunner(verbosity=0 if args.json else 2).run(suite)
    if not result.wasSuccessful() or not result.testsRun:
        return 1
    if not args.json:
        print('Recomputing the observations, interventions and state graph...', flush=True)
    data, digest, identity_digest = regenerate()
    native = native_runs(data, not args.json) if args.native else []
    outcome = {'study': data['study'], 'sha256': digest, 'tests': result.testsRun,
               'identity_sha256': identity_digest, 'interpreter': sys.version.split()[0],
               'evidence_match': True, 'native': native}
    if args.json:
        print(json.dumps(outcome, sort_keys=True))
    else:
        print('Evidence matched    ' + digest)
        print('Identity matched    ' + identity_digest)
        print('Native trials       ' + (str(len(native)) if args.native else 'not requested'))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, TrialError) as error:
        print('Replication stopped    ' + str(error), file=sys.stderr)
        sys.exit(1)
