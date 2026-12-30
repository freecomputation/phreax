"""Static, pipe-friendly output for workstation-preview."""
import os
import shutil
import sys
import textwrap

IVORY, CYAN, STEEL = 231, 117, 110
COLORS = {'OK': 121, 'WARN': 222, 'HOLD': 210, 'NOTE': 110}
END = '\033[0m'


def ink(text, color):
    return f'\033[38;5;{color}m{text}{END}'


class Console:
    def __init__(self, plain=False, stream=None):
        self.out = stream or sys.stdout
        size = shutil.get_terminal_size((80, 24))
        self.width = min(86, max(24, size.columns - 2))
        self.rich = (not plain and self.out.isatty() and 'NO_COLOR' not in os.environ
                     and os.environ.get('TERM', 'dumb') not in ('', 'dumb')
                     and (self.out.encoding or '').lower().replace('-', '') == 'utf8')

    def paint(self, text, color):
        if self.rich:
            return ink(text, color)
        return text.replace('·', '/').replace('—', '-').encode('ascii', 'replace').decode()

    def say(self, text='', color=IVORY):
        for line in textwrap.wrap(text, self.width, break_on_hyphens=False) or ['']:
            print(self.paint(line, color), file=self.out, flush=True)

    def banner(self, caption):
        self.say('workstation-preview  /  ' + caption, CYAN)

    def row(self, finding):
        color = COLORS[finding.level]
        if not self.rich or self.width < 50:
            self.say(f'{finding.level:<5} {finding.area}  {finding.message}')
            return
        label = self.paint(f' {finding.level:<5}', color) + self.paint(f' {finding.area:<13}', CYAN)
        lines = textwrap.wrap(finding.message, self.width - 21)
        print(label, lines[0], file=self.out)
        for line in lines[1:]:
            print(' ' * 21 + line, file=self.out)
        self.out.flush()
