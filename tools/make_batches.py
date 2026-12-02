"""Split the untranslated records of CMD00.TXB into translation batches.

Each batch becomes one work/es_block<N>.json (the same shape the importer and
tools/merge_blocks.py already consume), but for the translator it is written to
work/src/batch_NN.json with extra context: the original Japanese, whether the
record is a speaker name, whether a name record precedes it, how the original
closes a speech block (bf / 5c65 / none) and the surrounding records.

Batches are cut only after a `salto`/`vacio` (a page boundary) and never
between a `nombre` record and the text that follows it, so a scene is not split
in the middle of a speech.

Usage:
    python tools/make_batches.py                 # write work/src/batch_*.json
    python tools/make_batches.py --target 190    # records per batch
    python tools/make_batches.py --dry-run
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import txb_codec as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'work')
SRC_DIR = os.path.join(WORK, 'src')
SOURCE_TXB = C.BASE + r'\work\extract\V_ANGEL\CMD00   TXB'
ALL_JSON = os.path.join(WORK, 'es_blocks_all.json')

# Names that already have a settled Spanish form in blocks 1-3.
NAME_MAP = {
    'ムラクモ': 'MURAKUMO', 'ムラウモ': 'MURAKUMO', 'モラクモ': 'MURAKUMO',
    'ムラムモ': 'MURAKUMO',
    'ユキ': 'YUKI', 'レイコ': 'REIKO', 'ササメ': 'SASAME',
    'シノブ': 'SHINOBU', 'シノフ': 'SHINOBU',
    'クサナギ': 'KUSANAGI', 'ヒナムラ': 'HINAMURA', 'マミ': 'MAMI',
    'ケンゾウ': 'KENZO', 'ゴリ': 'GORI', 'スネイク': 'SNAKE',
    'スネーク': 'SNAKE', 'シカクラ': 'SHIKAKURA', 'ミサ': 'MISA',
    'カンドリ': 'KANDORI', '女': 'MUJER', '娘': 'CHICA',
    '警備員Ａ': 'GUARDIA A', '警備員Ｂ': 'GUARDIA B',
    'ホームレスＡ': 'VAGABUNDO A', 'ホームレスＢ': 'VAGABUNDO B',
    'ホームレスＣ': 'VAGABUNDO C', '警官': 'AGENTE', '？？？': '???',
}
CONTROL = re.compile(r'\{[0-9A-Fa-f]{2}\}')


def clean_name(raw):
    return raw.replace('\u3000', '').strip(' 『』')


def closers(rec):
    raw = rec['raw']
    body = raw[1:] if raw.startswith(b'\x1a') else raw
    if body.endswith(b'\x5c\x65'):
        return '5c65'
    if body.endswith(b'\xbf'):
        return 'bf'
    return 'none'


def embedded_name(rec):
    """Return the speaker prefix of a texto record such as ムラクモ「...」."""
    if rec['kind'] != 'texto' or '「' not in rec['text']:
        return None
    head = rec['text'].split('「', 1)[0]
    # strip control markers and padding
    head = CONTROL.sub('', head).replace('\u3000', '').strip()
    if not head or len(head) > 10:
        return None
    return head


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--target', type=int, default=190,
                    help='translatable records per batch (soft target)')
    ap.add_argument('--hard', type=int, default=240,
                    help='hard cap, cut even without a page boundary')
    ap.add_argument('--start-block', type=int, default=4)
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')

    recs, _ = C.parse(SOURCE_TXB)
    done = json.load(open(ALL_JSON, encoding='utf-8')) if os.path.exists(ALL_JSON) else {}
    by_id = {r['id']: r for r in recs}
    todo = [r['id'] for r in recs
            if r['kind'] in ('texto', 'nombre') and str(r['id']) not in done]
    print('records %d, translatable %d, already done %d, pending %d'
          % (len(recs), sum(1 for r in recs if r['kind'] in ('texto', 'nombre')),
             len(done), len(todo)))

    # Build batches, cutting only at page boundaries and never between a
    # `nombre` and the following text record.
    batches = []
    cur = []
    for rid in todo:
        rec = by_id[rid]
        # do not start a batch on the text that belongs to a name record
        if not cur and rec['kind'] == 'texto' and rid - 1 in by_id \
                and by_id[rid - 1]['kind'] == 'nombre':
            # leave it for the previous batch instead: handled below
            pass
        cur.append(rid)
        boundary = rec['kind'] in ('texto', 'nombre') and rid + 1 in by_id \
            and by_id[rid + 1]['kind'] in ('salto', 'vacio')
        if len(cur) >= args.target and boundary:
            batches.append(cur)
            cur = []
        elif len(cur) >= args.hard:
            batches.append(cur)
            cur = []
    if cur:
        if batches and len(cur) < 20:
            batches[-1].extend(cur)
        else:
            batches.append(cur)

    # repair: move a leading text record that follows a nombre into the
    # previous batch, so a name is never separated from its speech
    fixed = []
    for batch in batches:
        if fixed and by_id[batch[0]]['kind'] == 'texto' \
                and str(batch[0] - 1) not in done \
                and by_id.get(batch[0] - 1, {}).get('kind') == 'nombre' \
                and batch[0] - 1 in fixed[-1]:
            fixed[-1].append(batch.pop(0))
        fixed.append(batch)

    total = 0
    for n, batch in enumerate(fixed):
        block = args.start_block + n
        records = []
        for rid in batch:
            rec = by_id[rid]
            item = {'id': rid, 'kind': rec['kind']}
            if rec['kind'] == 'nombre':
                ja = clean_name(rec.get('speaker') or '')
                item['ja'] = ja
                item['name_es'] = NAME_MAP.get(ja)
            else:
                ja = rec['text']
                item['ja'] = ja
                item['closer'] = closers(rec)
                item['controls'] = CONTROL.findall(ja)
                emb = embedded_name(rec)
                if emb:
                    item['embedded_speaker_ja'] = emb
                    item['embedded_speaker_es'] = NAME_MAP.get(emb)
                prev = by_id.get(rid - 1)
                if prev is not None and prev['kind'] == 'nombre':
                    pja = clean_name(prev.get('speaker') or '')
                    item['after_name_ja'] = pja
                    item['after_name_es'] = NAME_MAP.get(pja)
            records.append(item)

        before = []
        for rid in range(max(0, batch[0] - 3), batch[0]):
            rec = by_id.get(rid)
            if rec:
                before.append({'id': rid, 'kind': rec['kind'],
                               'ja': rec.get('speaker') or rec['text']})
        after = []
        for rid in range(batch[-1] + 1, min(len(recs), batch[-1] + 4)):
            rec = by_id.get(rid)
            if rec:
                after.append({'id': rid, 'kind': rec['kind'],
                              'ja': rec.get('speaker') or rec['text']})

        payload = {
            'block': block,
            'output': 'work/es_block%d.json' % block,
            'ids': batch,
            'count': len(batch),
            'context_before': before,
            'records': records,
            'context_after': after,
        }
        total += len(batch)
        size = sum(len(r.get('ja', '')) for r in records)
        print('batch %02d -> es_block%-3d ids %4d-%-4d  %3d recs  %5d ja chars'
              % (n + 1, block, batch[0], batch[-1], len(batch), size))
        if not args.dry_run:
            os.makedirs(SRC_DIR, exist_ok=True)
            path = os.path.join(SRC_DIR, 'batch_%02d.json' % (n + 1))
            with open(path, 'w', encoding='utf-8') as fh:
                json.dump(payload, fh, ensure_ascii=False, indent=1)
                fh.write('\n')
    print('batches %d, records %d' % (len(fixed), total))
    if args.dry_run:
        print('dry run: nothing written')


if __name__ == '__main__':
    main()
