"""Repair a TSV written as UTF-8 bytes mis-decoded as CP1252/Latin-1.

The symptom is text like `ã€ŒÂ¡Hola!â€¦ã€\x8d`: every non-ASCII byte of the
real UTF-8 was taken as a separate Latin-1/CP1252 character.  The inverse is
deterministic:

    for each char -> its original byte (CP1252 when defined, else Latin-1)
    decode the resulting byte string as UTF-8

Usage:
    python tools/repair_mojibake.py work/src/es_block15.tsv
"""
import argparse
import sys


def unmojibake(text):
    out = bytearray()
    for ch in text:
        cp = ord(ch)
        if cp < 0x80:
            out.append(cp)
            continue
        try:
            out += ch.encode('cp1252')
        except UnicodeEncodeError:
            if cp <= 0xFF:
                out.append(cp)
            else:
                raise
    return out.decode('utf-8')


def looks_bad(text):
    return ('ã€' in text or 'Â¡' in text or 'Â¿' in text
            or 'â€' in text or 'Ã' in text or 'â˜' in text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('path', nargs='?')
    ap.add_argument('--all', action='store_true',
                    help='repair every work/src/es_block*.tsv')
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    if args.all:
        import glob
        import os
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        paths = sorted(glob.glob(os.path.join(root, 'work', 'src', 'es_block*.tsv')))
    elif args.path:
        paths = [args.path]
    else:
        raise SystemExit('give a path or --all')

    for path in paths:
        repair(path)


def repair(path):
    raw = open(path, encoding='utf-8').read()
    lines = raw.split('\n')
    fixed = 0
    out = []
    for line in lines:
        if '\t' in line:
            sid, text = line.split('\t', 1)
            if looks_bad(text):
                text = unmojibake(text)
                fixed += 1
            line = sid + '\t' + text
        out.append(line)
    fixed_text = '\n'.join(out)
    if looks_bad(fixed_text):
        raise SystemExit('%s still looks like mojibake; refusing to write' % path)
    open(path, 'w', encoding='utf-8', newline='').write(fixed_text)
    print('%s: repaired %d line(s)' % (path, fixed))


if __name__ == '__main__':
    main()
