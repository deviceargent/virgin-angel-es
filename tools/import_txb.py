"""Import Spanish dialogue into CMD00.TXB inside a copy of the game image.

Page model (measured in-game, see evidence/PAGE-MODEL.md):

  * the text box shows 34 full-width cells per line; the engine does NOT wrap,
    it keeps drawing past the frame, so lines must be split here
  * one page = 4 line advances; a record that is exactly 0x12 flushes the page
  * a speaker record (0x13 ...) draws `NAME「` on the current line and does not
    advance, so the following text record can start on the same line
  * an empty record advances one (blank) line
  * text records are read sequentially, so inserting extra records is safe
    (verified twice in-game: VA_insert.hdi, VA_insert2.hdi)

Input: a JSON object mapping record id -> Spanish text.

    { "0": "Son las 0:50. Bajo en el acceso de Shinkiba.", "3": "MURAKUMO" }

For texto records the text is wrapped to the cell budget and, when it needs
more than one line, the extra lines become new records inserted right after
the original one. For nombre records the text is the speaker name. Records
not named in the JSON are preserved byte for byte.

Preserved automatically: a leading 0x1A prefix, record order, page-break
records.  A shipped speech block ends with the two bytes 5C 65, but a rewritten
record ending that way can draw a half-width `¥e` instead of `」`, so the
closer is configurable (`--closer`, default `bf` = the 1-byte `」` slot, which
renders correctly and is verified in-game).

Usage:
    python tools/import_txb.py --json work/es.json --out output/test/VA_es.hdi
    python tools/import_txb.py --xlsx output/CMD00_TXB.xlsx --out output/test/VA_es.hdi
    python tools/import_txb.py --json work/es.json --dry-run

With --xlsx the Spanish text is read from the `espanol` column of the workbook
written by tools/export_txb.py (rows with an empty cell are left untouched).
"""
import argparse
import hashlib
import json
import os
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fat12
import txb_codec as C

SRC = r"C:\Users\inmul\Downloads\Virgin-Angel_PC-98_JA_HDI-Version\v8718_Virgin_Angel.hdi"
SRC_SHA = '3FA3320DE1A6E73E37FD3BD3E4F12403602BA9ADFDD7D9EED7C310ED3C97ECE2'
BOOT = 0x9400
TXB_PATH = '/V_ANGEL/CMD00   TXB'
SOURCE_TXB = C.BASE + r"\work\extract\V_ANGEL\CMD00   TXB"

CELLS_PER_LINE = 34          # measured: box interior, 16 px pitch
PAGE_LINES = 4               # measured: 4 line advances per page
# Measured (VA_probe_name2.hdi): with a 16-byte name the engine merged 12
# full-width chars and pushed 13 onto the next line, i.e. it budgets the name
# and the text in *bytes*: name_bytes + 1 (for 「) + text_bytes <= 42.
LINE_BYTES = 42
MIN_FIRST_LINE = 6           # do not merge text with a name if less room
PREFIX = b'\x1a'
SPEECH_END = b'\x5c\x65'     # 5C 65 closes a speaker block in the original
# The original closes a speech block with 5C 65, which the engine draws as `」`
# in Japanese records but as half-width `¥e` in some rewritten records
# (evidence/PAGE-MODEL.md, in-game probes VA_probe565d/e).  The 1-byte slot
# 0xBF is the reliable `」` glyph: measured on the same page, same line length.
QUOTE_SLOT = b'\xbf'
CLOSERS = '.,;:!?)]}”»%'
OPENERS = '¿¡“«(['


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


# ------------------------------------------------------------------ wrapping --
def wrap_lines(text, first_limit, limit):
    """Greedy word wrap on display cells; returns a list of lines."""
    words = text.split()
    lines = []
    cur = ''
    cur_limit = first_limit
    for word in words:
        candidate = word if not cur else cur + ' ' + word
        if len(candidate) <= cur_limit:
            cur = candidate
            continue
        if cur:
            lines.append(cur)
            cur = ''
            cur_limit = limit
        # hard-split a word that cannot fit on a fresh line
        while len(word) > cur_limit:
            lines.append(word[:cur_limit])
            word = word[cur_limit:]
            cur_limit = limit
        cur = word

    if cur:
        lines.append(cur)
    return fix_orphans(lines, limit)


def fix_orphans(lines, limit):
    """Keep closing punctuation with its word and opening marks off line ends."""
    out = [l for l in lines]
    i = 0
    while i < len(out):
        # a line that starts with punctuation: glue it to the previous line
        if i > 0 and out[i] and out[i][0] in CLOSERS:
            glued = out[i - 1] + out[i]
            if len(glued) <= limit:
                out[i - 1] = glued
                del out[i]
                continue
        # a line that ends with an opening mark: push its last word down
        if out[i] and out[i][-1] in OPENERS and ' ' in out[i]:
            head, tail = out[i].rsplit(' ', 1)
            out[i] = head
            if i + 1 < len(out):
                out[i + 1] = tail + ' ' + out[i + 1]
            else:
                out.append(tail)
        i += 1
    return [l for l in out if l]


# ------------------------------------------------------------- record model --
def describe(rec):
    raw = rec['raw']
    prefix = raw.startswith(PREFIX)
    body = raw[len(PREFIX):] if prefix else raw
    end = body.endswith(SPEECH_END)
    if end:
        body = body[:-len(SPEECH_END)]
    return prefix, end, body


def build_text_records(text, first_limit, limit, prefix, end, chars,
                       closer=SPEECH_END):
    """Encode one translated line into the record payload(s) it needs.

    `first_limit` is the room left on the line the speaker name shares;
    every following line uses the full `limit` because the name is only
    drawn once, at the start of the record.
    """
    lines = wrap_lines(text, first_limit, limit)
    recs = []
    for i, line in enumerate(lines):
        payload = C.encode_text(line, chars)
        if i == 0 and prefix:
            payload = PREFIX + payload
        if i == len(lines) - 1 and end and closer:
            payload += closer
        recs.append(payload)
    return lines, recs


# --------------------------------------------------------------- page model --
def count_full_page_saltos(records):
    """Count `salto` records that arrive when the page already holds 4 lines.

    The shipped script contains many of these (152) and block 1 was verified on
    screen: such a salto closes the full page and does NOT add a blank one, so
    they are kept as they are.
    """
    advances = 0
    count = 0
    for rec in records:
        kind = rec['kind']
        if kind == 'salto':
            if advances >= PAGE_LINES:
                count += 1
            advances = 0
        elif kind in ('texto', 'vacio'):
            if advances >= PAGE_LINES:
                # the engine would start a new page for this record
                advances = 0
            advances += 1
    return count


def simulate(records):
    """Return a list of pages; each page is a list of (id, kind, text)."""
    pages = []
    page = []
    advances = 0

    def flush():
        nonlocal page, advances
        if page:
            pages.append(page)
        page = []
        advances = 0

    for rec in records:
        kind = rec['kind']
        if kind == 'salto':
            flush()
            continue
        if kind == 'nombre':
            page.append((rec.get('id'), kind, rec.get('text', '')))
            if rec.get('name_break'):
                # the following text did not fit on the name line
                advances += 1
                if advances >= PAGE_LINES:
                    flush()
            continue
        page.append((rec.get('id'), kind, rec.get('text', '')[:40]))
        advances += 1
        if advances >= PAGE_LINES:
            flush()
    flush()
    return pages


def find_entry(fs, parts):
    clus = 0
    last = None
    for part in parts:
        raw = fs.root_raw() if clus == 0 else fs._cluster(clus)
        base = fs.root_off if clus == 0 else fs.data_off + (clus - 2) * fs.cluster_bytes
        hit = None
        for i in range(0, len(raw), 32):
            e = raw[i:i + 32]
            if e[0] == 0x00:
                break
            if e[0] == 0xE5:
                continue
            if e[:11].decode('latin1').rstrip() == part:
                hit = (base + i, e)
                break
        if hit is None:
            raise SystemExit('directory entry not found: %r' % part)
        last = hit
        clus = hit[1][26] | (hit[1][27] << 8)
    return last


def read_workbook(path):
    """Read id -> Spanish text from the `espanol` column of the exporter sheet."""
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True, data_only=True)
    if 'textos' not in wb.sheetnames:
        raise SystemExit("workbook has no 'textos' sheet: %s" % path)
    ws = wb['textos']
    header = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1))]
    try:
        i_id = header.index('id')
        i_es = header.index('espanol')
    except ValueError:
        raise SystemExit("workbook needs 'id' and 'espanol' columns")
    es = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        rid, text = row[i_id], row[i_es]
        if rid is None or not isinstance(text, str) or not text.strip():
            continue
        es[int(rid)] = text.strip()
    wb.close()
    return es


def main():
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument('--json', help='id -> Spanish text (JSON)')
    src.add_argument('--xlsx', help="exporter workbook; reads the 'espanol' column")
    ap.add_argument('--out', default='', help='output image (omit with --dry-run)')
    ap.add_argument('--cells', type=int, default=CELLS_PER_LINE)
    ap.add_argument('--closer', choices=('5c65', 'bf', 'none'), default='bf',
                    help='how a translated speech block is closed: 5c65 = the '
                         'original two bytes (draws `¥e` in rewritten records), '
                         'bf = the `」` slot (verified), none = no closer')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    closer = {'5c65': SPEECH_END, 'bf': QUOTE_SLOT, 'none': b''}[args.closer]

    if args.json:
        es = {int(k): v for k, v in
              json.load(open(args.json, encoding='utf-8')).items()}
    else:
        es = read_workbook(args.xlsx)
        print('workbook %s: %d translated row(s)' % (args.xlsx, len(es)))
    chars, _ = C.load_table()
    recs, meta = C.parse(SOURCE_TXB)

    before = [(r['id'], r['kind'], r['text']) for r in recs]

    plan = []
    final = []
    total_lines = 0
    for rec in recs:
        rid = rec['id']
        if rid not in es:
            final.append(rec)
            continue
        if rec['kind'] in ('salto', 'vacio'):
            plan.append(dict(id=rid, note='%s record ignored' % rec['kind']))
            final.append(rec)
            continue

        text = es[rid].strip()
        prefix, end, body = describe(rec)

        if rec['kind'] == 'nombre':
            payload = (PREFIX if prefix else b'') + C.encode_text(text, chars)
            final.append(dict(rec, raw=payload, length=len(payload),
                              text='', speaker=text, kind='nombre', id=rid))
            plan.append(dict(id=rid, speaker=text, lines=0))
            continue

        # A text record may start on the line carrying the speaker name.  The
        # original game merges them (`ムラクモ「ふあぁ～…` on one line), so the
        # budget is character based.  Caveat measured in-game: with an 8-char
        # name the engine merged 11-12 full-width chars but pushed 7 and 13 to
        # the next line, so the merge is not purely length driven yet
        # (evidence/PAGE-MODEL.md, "name line").  Lines are budgeted so the
        # text always fits even if the engine does not merge.
        prev = final[-1] if final else None
        limit = args.cells
        if prev is not None and prev.get('kind') == 'nombre':
            name_chars = len(prev.get('speaker') or '')
            limit = args.cells - (name_chars + 1)
            if limit < MIN_FIRST_LINE:
                prev['name_break'] = True
                plan.append(dict(id=prev.get('id'), name_break=True,
                                 name_chars=name_chars))
                limit = args.cells

        lines, payloads = build_text_records(text, limit, args.cells, prefix,
                                             end, chars, closer)
        total_lines += len(lines)
        for i, (line, payload) in enumerate(zip(lines, payloads)):
            new = dict(rec, id=rid if i == 0 else None, raw=payload,
                       length=len(payload), kind='texto', flags=[], unknown=[])
            new['text'] = C.decode_record(payload, chars)[0]
            final.append(new)
        plan.append(dict(id=rid, lines=lines, cells=[len(l) for l in lines],
                         inserted=len(lines) - 1, limit=limit))

    print('records %d -> %d' % (len(recs), len(final)))
    print('translated records: %d, generated lines: %d'
          % (len(es), total_lines))
    for item in plan:
        if 'lines' in item and item['lines']:
            print('  id %-5d limit %2d  %d line(s): %s'
                  % (item['id'], item['limit'], len(item['lines']),
                     ' | '.join('%s (%d)' % (l, n) for l, n in
                                zip(item['lines'], item['cells']))))

    new_txb = C.rebuild(final, trailing_nul=meta['trailing_nul'])
    print('TXB %d -> %d bytes' % (len(open(SOURCE_TXB, 'rb').read()), len(new_txb)))

    pages_before = simulate([dict(id=a, kind=b, text=t) for a, b, t in before])
    pages_after = simulate(final)
    print('pages %d -> %d' % (len(pages_before), len(pages_after)))
    fp_before = count_full_page_saltos(
        [dict(id=a, kind=b, text=t) for a, b, t in before])
    fp_after = count_full_page_saltos(final)
    print('saltos on an already-full page: %d before, %d after '
          '(kept: measured to close the page without adding a blank one)'
          % (fp_before, fp_after))

    if args.dry_run:
        touched = set(es)
        shown = 0
        for n, page in enumerate(pages_after, 1):
            if not any(rid in touched for rid, _, _ in page):
                continue
            shown += 1
            print('page %2d:' % n)
            for rid, kind, text in page:
                mark = '*' if rid in touched else ' '
                print('  %s %-6s %-7s %s' % (mark, rid, kind, text))
        print('%d affected page(s); dry run: nothing written' % shown)
        return

    src = open(SRC, 'rb').read()
    if sha(src) != SRC_SHA:
        raise SystemExit('source image hash changed - refusing to work')
    out = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    shutil.copyfile(SRC, out)

    fs = fat12.Fat12RW(out, BOOT)
    files = []
    fat12.walk(fs, 0, '', files)
    entry = next(f for f in files if f['path'] == TXB_PATH)
    clusters = fs.chain(entry['cluster'])
    entry_off, _ = find_entry(fs, ['V_ANGEL', 'CMD00   TXB'])

    need_total = -(-len(new_txb) // fs.cluster_bytes)
    need = need_total - len(clusters)
    print('clusters %d (%d bytes) -> %d needed for %d bytes'
          % (len(clusters), len(clusters) * fs.cluster_bytes, need_total,
             len(new_txb)))
    if need > 0:
        free_before = len(fs.free_clusters())
        fs.extend(clusters[-1], need)
        clusters = fs.chain(entry['cluster'])
        if len(clusters) != need_total:
            raise SystemExit('cluster extension failed: %d != %d'
                             % (len(clusters), need_total))
        print('allocated %d cluster(s); free clusters %d -> %d'
              % (need, free_before, len(fs.free_clusters())))

    fh = fs.f
    for i, c in enumerate(clusters):
        piece = new_txb[i * fs.cluster_bytes:(i + 1) * fs.cluster_bytes]
        if not piece:
            break
        fh.seek(fs.data_off + (c - 2) * fs.cluster_bytes)
        fh.write(piece + b'\x00' * (fs.cluster_bytes - len(piece)))
    if len(new_txb) != entry['size']:
        fh.seek(entry_off + 28)
        fh.write(struct.pack('<I', len(new_txb)))
    fh.flush()
    fs.f.close()

    # ---- verification -----------------------------------------------------
    fs2 = fat12.Fat12(out, BOOT)
    files2 = []
    fat12.walk(fs2, 0, '', files2)
    entry2 = next(f for f in files2 if f['path'] == TXB_PATH)
    back = fs2.read_chain(entry2['cluster'], entry2['size'])
    body = bytes(b ^ 0xFF for b in back[4:])
    raw_recs = body.split(b'\x00')
    expect = [r['raw'] for r in final]
    ok = back == new_txb and raw_recs == expect
    print('read-back identical %s, size %d, records %d'
          % (back == new_txb, entry2['size'], len(raw_recs)))
    if not ok:
        raise SystemExit('read-back verification failed')

    changed = []
    for f1, f2 in zip(files, files2):
        if f1.get('dir') or f1['path'] == TXB_PATH:
            continue
        a = fs2.read_chain(f1['cluster'], f1['size']) if f1['size'] else b''
        b = fs2.read_chain(f2['cluster'], f2['size']) if f2['size'] else b''
        if a != b:
            changed.append(f1['path'])
    print('other files changed:', changed or 'none')

    new = open(out, 'rb').read()
    diff = [i for i in range(len(src)) if src[i] != new[i]]
    allowed = [(fs.data_off + (c - 2) * fs.cluster_bytes, fs.cluster_bytes)
               for c in clusters]
    allowed += [(fs.fat_off, fs.fatsz * fs.bps * fs.nfats), (entry_off + 28, 4)]
    outside = [d for d in diff if not any(a <= d < a + n for a, n in allowed)]
    print('image bytes changed %d, outside TXB + size field %d'
          % (len(diff), len(outside)))
    if outside or changed:
        raise SystemExit('unexpected changes outside the text bank')

    report = dict(source=SRC, source_sha256=SRC_SHA, patched=out,
                  patched_sha256=sha(new), cells_per_line=args.cells,
                  page_lines=PAGE_LINES,
                  old_record_count=len(recs), new_record_count=len(final),
                  old_txb_size=entry['size'], new_txb_size=len(new_txb),
                  old_cluster_count=len(fs.chain(entry['cluster'])) - need,
                  new_cluster_count=len(clusters),
                  pages_before=len(pages_before), pages_after=len(pages_after),
                  full_page_saltos_before=fp_before,
                  full_page_saltos_after=fp_after,
                  translated=plan, changed_bytes=len(diff),
                  changed_outside_allowed=len(outside),
                  other_files_changed=changed)
    with open(out + '.report.json', 'w', encoding='utf-8') as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1, default=str)
    print('image  ->', out)
    print('report ->', out + '.report.json')


if __name__ == '__main__':
    main()
