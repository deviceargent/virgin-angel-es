"""Normalize recurring terminology and punctuation across every batch.

The batches are translated independently, so a few forms drift.  This applies
a conservative table to work/es_block*.json and their TSVs:

  * Japanese full stop/comma -> Spanish;
  * `body drug` / `fármaco corporal` -> `biodroga` (the settled term);
  * `la coño` -> `el coño`;
  * guillemets and en/em dashes -> encodable equivalents.

It never rewrites a sentence; it only replaces exact strings.  Run it after
finalizing batches and before merge/build.

Usage:
    python tools/normalize_terms.py [--dry-run]
"""
import argparse
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'work')
SRC = os.path.join(WORK, 'src')

RULES = [
    ('。', '.'),
    ('、', ','),
    ('un body drag exclusivo', 'una biodroga exclusiva'),
    ('un body drag exclusiva', 'una biodroga exclusiva'),
    ('del body drag', 'de la biodroga'),
    ('body drag', 'biodroga'),
    ('Body Drag', 'Biodroga'),
    ('body drug', 'biodroga'),
    ('Body Drug', 'Biodroga'),
    ('fármaco corporal', 'biodroga'),
    ('Fármaco corporal', 'Biodroga'),
    ('la coño', 'el coño'),
    ('«', '“'),
    ('»', '”'),
    ('–', '-'),
    ('—', '-'),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')

    files = [p for p in glob.glob(os.path.join(WORK, 'es_block*.json'))
             if re.search(r'es_block\d+\.json$', os.path.basename(p))]
    total = 0
    for path in sorted(files):
        data = json.load(open(path, encoding='utf-8'))
        changed = {}
        for rid, text in data.items():
            new = text
            for old, rep in RULES:
                new = new.replace(old, rep)
            if new != text:
                changed[rid] = (text, new)
                data[rid] = new
        if not changed:
            continue
        total += len(changed)
        block = re.search(r'es_block(\d+)\.json$', path).group(1)
        print('es_block%s: %d string(s)' % (block, len(changed)))
        for rid, (old, new) in list(changed.items())[:4]:
            print('   %s' % rid)
            print('     - %s' % old[:90])
            print('     + %s' % new[:90])
        if not args.dry_run:
            with open(path, 'w', encoding='utf-8') as fh:
                json.dump(data, fh, ensure_ascii=False, indent=2)
                fh.write('\n')
            tsv = os.path.join(SRC, 'es_block%s.tsv' % block)
            if os.path.exists(tsv):
                lines = open(tsv, encoding='utf-8').read().split('\n')
                out = []
                for line in lines:
                    if '\t' in line:
                        sid, text = line.split('\t', 1)
                        for old, rep in RULES:
                            text = text.replace(old, rep)
                        line = sid + '\t' + text
                    out.append(line)
                open(tsv, 'w', encoding='utf-8', newline='').write('\n'.join(out))
    print('normalized strings: %d%s'
          % (total, ' (dry run)' if args.dry_run else ''))


if __name__ == '__main__':
    main()
