"""Verify or extract the exact research kit embedded in The Living System."""

import argparse
import hashlib
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
BOOK = ROOT / 'research/the-living-system.pdf'
FILES = (
    'console_core/event_matrix.py',
    'console_core/decision_engine.py',
    'backend/handoff.py',
    'research/study01.py',
    'research/finite.py',
    'research/test_model.py',
    'console_core/observations.py',
    'backend/transfer.py',
    'research/test_transport.py',
    'research/reproduce.py',
    'research/replay.js',
    'research/unpack.py',
    'research/book.js',
    'research/identity.py',
    'research/audit.js',
    'research/manuscript.md',
    'research/notes.json',
    'research/evidence.json',
    'research/identity.json',
    'LICENSE',
)
HEADER = re.compile(rb'^%TRINITY01 ([A-Za-z0-9_./-]+) ([0-9]{1,7}) ([0-9a-f]{64})$',
                    re.MULTILINE)


def kit(data):
    if len(data) > 4000000 or not data.startswith(b'%PDF-1.'):
        raise ValueError('expected the study 01 PDF')
    files = {}
    for entry in HEADER.finditer(data):
        name = entry[1].decode('ascii')
        if name not in FILES or name in files:
            raise ValueError('unexpected or repeated attachment')
        start = data.index(b'\nstream\n', entry.end(), entry.end() + 256) + 8
        stop = data.index(b'>\nendstream', start)
        content = bytes.fromhex(data[start:stop].decode('ascii'))
        if (len(content) != int(entry[2]) or
                hashlib.sha256(content).hexdigest() != entry[3].decode('ascii')):
            raise ValueError('attachment differs from its record')
        files[name] = content
    if set(files) != set(FILES):
        raise ValueError('incomplete study')
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--book', type=Path, default=BOOK)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true', help='compare the checkout to the PDF')
    mode.add_argument('--into', type=Path, help='create a new directory for the study kit')
    args = parser.parse_args()
    with args.book.open('rb') as stream:
        files = kit(stream.read(4000001))
    if args.check:
        for name in FILES:
            if files[name] != (ROOT / name).read_bytes():
                raise ValueError('book needs rebuilding for ' + name)
    else:
        args.into.mkdir(mode=0o700)
        for name in FILES:
            target = args.into / name
            target.parent.mkdir(exist_ok=True)
            with target.open('xb') as output:
                output.write(files[name])
    print('Verified %d files. No research code was executed.' % len(files))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        print('Book check failed    ' + str(error), file=sys.stderr)
        sys.exit(1)
