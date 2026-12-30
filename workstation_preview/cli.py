"""Command-line entry point for the Trinity in-place distribution."""
import argparse
from pathlib import Path
import sys

from . import probe
from .terminal import Console, CYAN, STEEL


def report(console, home):
    console.banner('01  /  READINESS')
    rows = []
    for row in probe.inspect(home):
        console.row(row)
        rows.append(row)
    console.say()
    console.banner('02  /  PERSONAL STAGES')
    for stage, title in (('toolkit', 'Trinity diagnostics, system-console and terminal'),
                         ('desktop', 'MATE theme and icons. Retain wallpaper and panel layout.')):
        blocked = any(r.blocks(stage) for r in rows)
        console.row(probe.Finding('HOLD' if blocked else 'NOTE', stage, title))
    console.say('System packages, boot, firmware, encryption and security-guardian stay separate.', STEEL)
    return rows


def preview(console):
    console.banner('REHEARSAL  /  NO CHANGES')
    for number, detail in enumerate((
            'Inspect platform, power, storage and package readiness.',
            'Compare security-guardian with the live runtime controls.',
            'Prepare the reviewed workstation package.',
            'Preserve vendor identity and install the package.',
            'Activate the desktop theme and retain personal settings.',
            'Verify files, the desktop and runtime settings.'), 1):
        console.say('%02d/06  %s' % (number, detail))
    console.say('Trial recovery requires a complete offline guest snapshot.', STEEL)
    console.say('No checks ran. No files or settings changed.', STEEL)


def main(argv, prog='trinityctl'):
    parser = argparse.ArgumentParser(prog=prog, description=__doc__)
    parser.add_argument('action', nargs='?', default='plan', choices=('plan', 'preview'))
    parser.add_argument('--plain', action='store_true', help='plain text without terminal effects')
    args = parser.parse_args(argv)
    console = Console(args.plain)
    try:
        if args.action == 'preview':
            preview(console)
            return 0
        rows = report(console, Path.home())
        console.say('Read-only assessment. No changes made.', CYAN)
        return int(any(r.level == 'HOLD' for r in rows))
    except KeyboardInterrupt:
        return 130
    except OSError:
        print('workstation-preview could not complete the assessment.', file=sys.stderr)
        return 1
