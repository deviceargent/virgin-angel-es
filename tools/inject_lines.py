"""Rewrite one or more CMD00.TXB records in an image copy (generic experiment tool).

    --text   ID=TEXT   encode TEXT with txb_codec (full-width ASCII, accents, slots)
    --bytes  ID=HEX    write raw record bytes (for control-code experiments)

Example (box-width ruler on one line, inline 0x12 on the next):

    python tools/inject_lines.py --out output/test/VA_ruler.hdi \
        --text 0=AAAAAAAA... --bytes 1=8812 88

Every record not named on the command line is preserved byte for byte, and the
file size field is patched when the rebuilt TXB changes length. The source image
is hashed first and never written.

Writes <out>.report.json next to the image.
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


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


def dir_entries(fs, clus):
    if clus == 0:
        base, raw = fs.root_off, fs.root_raw()
    else:
        base = None
        raw = b''
        for c in fs.chain(clus):
            # entries of a subdirectory always live in one cluster here
            base = fs.data_off + (c - 2) * fs.cluster_bytes
            raw = fs._cluster(c)
            break
    for i in range(0, len(raw), 32):
        e = raw[i:i + 32]
        if e[0] == 0x00:
            return
        if e[0] == 0xE5:
            continue
        yield base + i, e


def find_entry(fs, parts):
    clus = 0
    for part in parts:
        for off, e in dir_entries(fs, clus):
            if e[:11].decode('latin1').rstrip() == part:
                clus = e[26] | (e[27] << 8)
                last = (off, e)
                break
        else:
            raise SystemExit('directory entry not found: %r' % part)
    return last


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--text', action='append', default=[])
    ap.add_argument('--bytes', action='append', default=[])
    ap.add_argument('--insert-text', action='append', default=[],
                    help='ID=TEXT: insert a new record *before* record ID')
    ap.add_argument('--insert-bytes', action='append', default=[],
                    help='ID=HEX: insert raw record bytes before record ID')
    ap.add_argument('--note', default='')
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')

    chars, _ = C.load_table()
    edits = {}
    for spec in args.text:
        rid, text = spec.split('=', 1)
        edits[int(rid)] = C.encode_text(text, chars)
    for spec in args.bytes:
        rid, hexs = spec.split('=', 1)
        edits[int(rid)] = bytes.fromhex(hexs)

    inserts = {}
    for spec in list(args.insert_text) + list(args.insert_bytes):
        rid, value = spec.split('=', 1)
        if spec in args.insert_text:
            payload = C.encode_text(value, chars)
        else:
            payload = bytes.fromhex(value)
        inserts.setdefault(int(rid), []).append(payload)

    if not edits and not inserts:
        raise SystemExit('nothing to change: pass --text/--bytes/--insert-*')

    src = open(SRC, 'rb').read()
    if sha(src) != SRC_SHA:
        raise SystemExit('source image hash changed - refusing to work')
    out = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    shutil.copyfile(SRC, out)

    fs = fat12.Fat12(out, BOOT)
    files = []
    fat12.walk(fs, 0, '', files)
    entry = next(f for f in files if f['path'] == TXB_PATH)
    clusters = fs.chain(entry['cluster'])
    capacity = len(clusters) * fs.cluster_bytes
    entry_off, _ = find_entry(fs, ['V_ANGEL', 'CMD00   TXB'])
    print('TXB %d bytes, %d clusters (capacity %d)'
          % (entry['size'], len(clusters), capacity))

    recs, meta = C.parse(C.BASE + r"\work\extract\V_ANGEL\CMD00   TXB")
    for rid, payload in edits.items():
        if rid >= len(recs):
            raise SystemExit('record %d does not exist' % rid)
        old = recs[rid]
        print('record %4d: %s  %d -> %d bytes' % (rid, old['kind'],
                                                  old['length'], len(payload)))
        print('   was:', repr(old['text']))
        print('   now:', repr(C.decode_record(payload, chars)[0]))
        recs[rid] = dict(old, raw=payload, length=len(payload),
                         text=C.decode_record(payload, chars)[0])

    # build the final record list, honouring insertions before original indices
    final = []
    shifts = {}
    for i, r in enumerate(recs):
        for payload in inserts.get(i, []):
            shifts[i] = shifts.get(i, 0) + 1
            final.append(dict(id=None, offset=None, length=len(payload),
                              raw=payload,
                              text=C.decode_record(payload, chars)[0],
                              speaker=C.decode_record(payload, chars)[1],
                              kind='insertado', flags=[], unknown=[]))
        final.append(r)
    for payload in inserts.get(len(recs), []):
        shifts[len(recs)] = shifts.get(len(recs), 0) + 1
        final.append(dict(id=None, offset=None, length=len(payload),
                          raw=payload, text=C.decode_record(payload, chars)[0],
                          speaker=C.decode_record(payload, chars)[1],
                          kind='insertado', flags=[], unknown=[]))

    new_txb = C.rebuild(final, trailing_nul=meta['trailing_nul'])
    if len(new_txb) > capacity:
        raise SystemExit('record growth exceeds the cluster chain')
    print('records %d -> %d, TXB %d -> %d bytes'
          % (len(recs), len(final), entry['size'], len(new_txb)))

    with open(out, 'r+b') as fh:
        for i, c in enumerate(clusters):
            piece = new_txb[i * fs.cluster_bytes:(i + 1) * fs.cluster_bytes]
            if not piece:
                break
            fh.seek(fs.data_off + (c - 2) * fs.cluster_bytes)
            fh.write(piece + b'\x00' * (fs.cluster_bytes - len(piece)))
        if len(new_txb) != entry['size']:
            fh.seek(entry_off + 28)
            fh.write(struct.pack('<I', len(new_txb)))

    fs2 = fat12.Fat12(out, BOOT)
    files2 = []
    fat12.walk(fs2, 0, '', files2)
    entry2 = next(f for f in files2 if f['path'] == TXB_PATH)
    back = fs2.read_chain(entry2['cluster'], entry2['size'])
    body = bytes(b ^ 0xFF for b in back[4:])
    raw_recs = body.split(b'\x00')
    if meta['trailing_nul'] and raw_recs and raw_recs[-1] == b'':
        raw_recs = raw_recs[:-1]
    ok = (entry2['size'] == len(new_txb) and back == new_txb
          and raw_recs == [r['raw'] for r in final])
    print('read-back identical %s, size %d, records %d'
          % (back == new_txb, entry2['size'], len(raw_recs)))
    if not ok:
        raise SystemExit('read-back verification failed')
    for rid in edits:
        idx = rid + sum(n for i, n in shifts.items() if i <= rid)
        if raw_recs[idx] != edits[rid]:
            raise SystemExit('record %d read-back mismatch' % rid)

    changed = []
    for f1, f2 in zip(files, files2):
        if f1.get('dir') or f1['path'] == TXB_PATH:
            continue
        a = fs.read_chain(f1['cluster'], f1['size']) if f1['size'] else b''
        b = fs2.read_chain(f2['cluster'], f2['size']) if f2['size'] else b''
        if a != b:
            changed.append(f1['path'])
    print('other files changed:', changed or 'none')

    new = open(out, 'rb').read()
    diff = [i for i in range(len(src)) if src[i] != new[i]]
    allowed = [(fs.data_off + (c - 2) * fs.cluster_bytes, fs.cluster_bytes)
               for c in clusters] + [(entry_off + 28, 4)]
    outside = [d for d in diff if not any(a <= d < a + n for a, n in allowed)]
    print('image bytes changed %d, outside TXB + size field %d'
          % (len(diff), len(outside)))
    if outside or changed:
        raise SystemExit('unexpected changes outside the text bank')

    report = dict(source=SRC, source_sha256=SRC_SHA, patched=out,
                  patched_sha256=sha(new), note=args.note,
                  records={str(k): dict(bytes=len(v), hex=v.hex(' ').upper(),
                                        text=C.decode_record(v, chars)[0])
                           for k, v in edits.items()},
                  inserted=[dict(before=i, bytes=len(p), hex=p.hex(' ').upper(),
                                 text=C.decode_record(p, chars)[0])
                            for i, ps in inserts.items() for p in ps],
                  old_record_count=len(recs), new_record_count=len(final),
                  old_txb_size=entry['size'], new_txb_size=len(new_txb),
                  changed_bytes=len(diff), changed_outside_allowed=len(outside),
                  other_files_changed=changed)
    with open(out + '.report.json', 'w', encoding='utf-8') as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print('image  ->', out)
    print('report ->', out + '.report.json')


if __name__ == '__main__':
    main()
