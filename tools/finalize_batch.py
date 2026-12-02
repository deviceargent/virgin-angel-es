"""Validate work/src/es_blockN.tsv and write work/es_blockN.json.

The translator writes one `id<TAB>text` line per record.  This tool checks the
mechanical rules from work/TRANSLATION_BRIEF.md (coverage, control markers,
speech closers, name records, no leftover Japanese) and only then emits the
JSON the importer consumes.

Usage:
    python tools/finalize_batch.py 4            # one batch
    python tools/finalize_batch.py --all        # every batch present
    python tools/finalize_batch.py --all --strict
"""
import argparse
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'work', 'src')
WORK = os.path.join(ROOT, 'work')
CONTROL = re.compile(r'\{[0-9A-Fa-f]{2}\}')
JP = re.compile(r'[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]')


def load_batch(path):
    return json.load(open(path, encoding='utf-8'))


def check(block, strict):
    batch_path = os.path.join(SRC, 'batch_%02d.json' % (block - 3))
    tsv_path = os.path.join(SRC, 'es_block%d.tsv' % block)
    if not os.path.exists(batch_path):
        return ['batch source missing: %s' % batch_path], None
    batch = load_batch(batch_path)
    ids = batch['ids']
    expected = {r['id']: r for r in batch['records']}
    errs = []
    if not os.path.exists(tsv_path):
        return ['tsv missing: %s' % tsv_path], None

    seen = {}
    raw = open(tsv_path, encoding='utf-8').read()
    if '\r' in raw:
        errs.append('CR found; the file must use LF only')
    for n, line in enumerate(raw.split('\n'), 1):
        if not line.strip():
            continue
        if '\t' not in line:
            errs.append('line %d has no TAB: %r' % (n, line[:60]))
            continue
        sid, text = line.split('\t', 1)
        try:
            rid = int(sid.strip())
        except ValueError:
            errs.append('line %d bad id: %r' % (n, sid))
            continue
        if rid in seen:
            errs.append('duplicate id %d' % rid)
        seen[rid] = text

    missing = [i for i in ids if i not in seen]
    extra = [i for i in seen if i not in expected]
    if missing:
        errs.append('missing ids (%d): %s%s'
                    % (len(missing), missing[:18],
                       '...' if len(missing) > 18 else ''))
    if extra:
        errs.append('unexpected ids (%d): %s%s'
                    % (len(extra), extra[:18], '...' if len(extra) > 18 else ''))

    for rid, text in seen.items():
        rec = expected.get(rid)
        if rec is None:
            continue
        where = 'id %d' % rid
        if not text.strip():
            errs.append('%s: empty text' % where)
            continue
        if '\t' in text:
            errs.append('%s: TAB inside text' % where)
        if text != text.strip():
            errs.append('%s: leading/trailing whitespace' % where)
        if JP.search(text):
            errs.append('%s: leftover Japanese: %r' % (where, text[:50]))
        if '\u3000' in text:
            errs.append('%s: full-width space U+3000 (use a normal space)' % where)
        want = sorted(CONTROL.findall(rec.get('ja', '')))
        got = sorted(CONTROL.findall(text))
        if want != got:
            errs.append('%s: controls %s != original %s' % (where, got, want))

        if rec['kind'] == 'nombre':
            if '「' in text or '」' in text:
                errs.append('%s: name record contains quote marks' % where)
            if len(text) > 14:
                errs.append('%s: name too long (%d chars): %r'
                            % (where, len(text), text))
        else:
            closer = rec.get('closer')
            body = CONTROL.sub('', text).lstrip()
            emb = rec.get('embedded_speaker_es')
            if rec.get('after_name_es') and body.startswith('「'):
                errs.append('%s: starts with 「 after a separate name record'
                            % where)
            if closer == '5c65' and text.endswith('」'):
                errs.append('%s: closer 5c65 but text ends with 」 (double close)'
                            % where)
            if closer == 'bf' and not text.endswith('」'):
                errs.append('%s: closer bf but text does not end with 」' % where)
            if emb and not body.startswith(emb + '「'):
                errs.append('%s: expected %r at start, got %r'
                            % (where, emb + '「', text[:30]))
            if len(text) > 600:
                errs.append('%s: suspiciously long (%d chars)' % (where, len(text)))

    if errs and strict:
        return errs, None
    es = {str(rid): seen[rid] for rid in ids if rid in seen}
    return errs, es


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('block', nargs='?', type=int)
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--strict', action='store_true',
                    help='do not write a JSON when there are errors')
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')

    if args.all:
        blocks = sorted(int(re.search(r'es_block(\d+)\.tsv$', p).group(1))
                        for p in glob.glob(os.path.join(SRC, 'es_block*.tsv')))
    elif args.block:
        blocks = [args.block]
    else:
        raise SystemExit('give a block number or --all')

    bad = 0
    for block in blocks:
        errs, es = check(block, args.strict)
        if errs:
            bad += 1
            print('== es_block%d: %d issue(s)' % (block, len(errs)))
            for e in errs[:40]:
                print('   ', e)
            if len(errs) > 40:
                print('    ... %d more' % (len(errs) - 40))
        if es is not None:
            out = os.path.join(WORK, 'es_block%d.json' % block)
            with open(out, 'w', encoding='utf-8') as fh:
                json.dump(es, fh, ensure_ascii=False, indent=2)
                fh.write('\n')
            print('== es_block%d: %d strings -> %s' % (block, len(es), out))
        elif errs:
            print('   not written (errors)')
    sys.exit(1 if bad and args.strict else 0)


if __name__ == '__main__':
    main()
