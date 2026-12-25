import argparse
import json
import re
import sys
from pathlib import Path
from . import __version__

ASSIGNMENT = re.compile(r'^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$')


def parse(text):
    """Read single-line dotenv assignments, rejecting ambiguous syntax."""
    keys = set()
    duplicates = set()
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        match = ASSIGNMENT.fullmatch(line)
        if not match:
            raise ValueError(f'unsupported assignment at line {number}')
        key, value = match.groups()
        if value.startswith(('"', "'")):
            quote = value[0]
            # A closing quote must be followed only by whitespace or a comment.
            # Explicitly find first unescaped closing quote.
            escaped = False
            end = None
            for i, char in enumerate(value[1:], 1):
                if escaped:
                    escaped = False
                elif char == '\\':
                    escaped = True
                elif char == quote:
                    end = i
                    break
            if end is None or not re.fullmatch(r'\s*(?:#.*)?', value[end+1:]):
                raise ValueError(f'unsupported quoted value at line {number}')
        if key in keys:
            duplicates.add(key)
        keys.add(key)
    return keys, duplicates


def compare(expected, actual):
    want, want_dup = parse(expected)
    have, have_dup = parse(actual)
    return {'missing': sorted(want - have), 'extra': sorted(have - want),
            'duplicate_expected': sorted(want_dup), 'duplicate_actual': sorted(have_dup)}


def main(argv=None):
    parser = argparse.ArgumentParser(description='Compare dotenv variable names without printing values.')
    parser.add_argument('expected', nargs='?', default='.env.example')
    parser.add_argument('actual', nargs='?', default='.env')
    parser.add_argument('--strict', action='store_true', help='also fail on unexpected keys')
    parser.add_argument('--json', action='store_true', help='output a JSON report')
    parser.add_argument('--version', action='version', version=__version__)
    args = parser.parse_args(argv)
    try:
        expected = Path(args.expected).read_text(encoding='utf-8-sig')
        actual = Path(args.actual).read_text(encoding='utf-8-sig')
        report = compare(expected, actual)
    except (OSError, UnicodeError):
        print('config-gap: cannot read an input file', file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f'config-gap: {exc}', file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for label, keys in report.items():
            print(f'{label.replace("_", " ").capitalize()}: {", ".join(keys) or "none"}')
    return int(bool(report['missing'] or report['duplicate_expected'] or report['duplicate_actual'] or (args.strict and report['extra'])))


if __name__ == '__main__':
    sys.exit(main())
