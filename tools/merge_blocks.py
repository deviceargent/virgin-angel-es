"""Merge every work/es_block*.json into the single translation source.

The per-batch files stay small and reviewable; the importer always reads the
merged file. A duplicate id is only accepted when both files carry the same
text, so a re-cut batch cannot silently disagree with an older one.

Usage:
    python tools/merge_blocks.py            # write work/es_blocks_all.json
    python tools/merge_blocks.py --check    # only report, write nothing
"""
import argparse
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WORK = os.path.join(ROOT, 'work')
OUT = os.path.join(WORK, 'es_blocks_all.json')

# Only per-batch sources: es_block1.json, es_block2.json, ...  The aggregate
# files (es_blocks_1_2.json, es_blocks_all.json) and hand-merged copies must
# not be read back in, or a stale aggregate could override a fresh batch.
BATCH = re.compile(r'^es_block\d+\.json$')


def batch_files():
    found = [p for p in glob.glob(os.path.join(WORK, 'es_block*.json'))
             if BATCH.match(os.path.basename(p))]
    return sorted(found)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')

    paths = batch_files()
    merged = {}
    origin = {}
    for path in paths:
        data = json.load(open(path, encoding='utf-8'))
        for key, text in data.items():
            if key in merged and merged[key] != text:
                raise SystemExit('id %s differs between %s and %s'
                                 % (key, origin[key], path))
            merged[key] = text
            origin[key] = path

    ids = sorted(int(k) for k in merged)
    print('files %d, strings %d, ids %d-%d'
          % (len(paths), len(merged), ids[0], ids[-1]))
    missing = [i for i in range(ids[0], ids[-1] + 1) if str(i) not in merged]
    if missing:
        print('gaps inside the range: %d (normal: salto/vacio ids)'
              % len(missing))
    if args.check:
        print('check only: nothing written')
        return
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(merged, fh, ensure_ascii=False, indent=2)
        fh.write('\n')
    print('wrote', OUT)


if __name__ == '__main__':
    main()
