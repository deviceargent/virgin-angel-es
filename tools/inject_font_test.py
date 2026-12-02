"""Build a test image whose dialogue uses the injected Spanish accent glyphs.

Two independent halves of the experiment:
  * output/font/FREECG98_ES.BMP  (tools/make_accent_font.py) supplies the glyphs
  * this script rewrites one text record with the matching SJIS pairs

The record bytes are the same 2-byte kanji path the game already uses; only
the code range (ku 85) is new. Everything else stays byte-identical.

Safety: the source image is hashed before use and never written.

Output: output/test/VA_font_es.hdi + output/test/inject_font_report.json
"""
import hashlib
import json
import os
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fat12
import txb_codec as C

BASE = C.BASE
SRC = r"C:\Users\inmul\Downloads\Virgin-Angel_PC-98_JA_HDI-Version\v8718_Virgin_Angel.hdi"
SRC_SHA = '3FA3320DE1A6E73E37FD3BD3E4F12403602BA9ADFDD7D9EED7C310ED3C97ECE2'
BOOT = 0x9400
OUTDIR = BASE + r"\output\test"
DST = OUTDIR + r"\VA_font_es.hdi"
TARGET_ID = 0
SPANISH = 'áéíóú ñü ÁÉÍÓÚ ÑÜ ¿¡ 2080'

sys.stdout.reconfigure(encoding='utf-8')
os.makedirs(OUTDIR, exist_ok=True)


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


def dir_entries_with_offsets(fs, clus):
    if clus == 0:
        base, raw = fs.root_off, fs.root_raw()
        for i in range(0, len(raw), 32):
            e = raw[i:i + 32]
            if e[0] == 0x00:
                return
            if e[0] == 0xE5:
                continue
            yield base + i, e
    else:
        for c in fs.chain(clus):
            base = fs.data_off + (c - 2) * fs.cluster_bytes
            raw = fs._cluster(c)
            for i in range(0, len(raw), 32):
                e = raw[i:i + 32]
                if e[0] == 0x00:
                    return
                if e[0] == 0xE5:
                    continue
                yield base + i, e


def find_entry(fs, parts):
    clus = 0
    hit = None
    for part in parts:
        for off, e in dir_entries_with_offsets(fs, clus):
            if e[:11].decode('latin1').rstrip() == part:
                hit = (off, e)
                clus = e[26] | (e[27] << 8)
                break
        else:
            raise SystemExit('directory entry not found: %r' % part)
    return hit


src_bytes = open(SRC, 'rb').read()
if sha(src_bytes) != SRC_SHA:
    raise SystemExit('source image hash changed - refusing to work')
shutil.copyfile(SRC, DST)
print('copy ->', DST)

fs = fat12.Fat12(DST, BOOT)
files = []
fat12.walk(fs, 0, '', files)
entry = next(f for f in files if f['path'] == '/V_ANGEL/CMD00   TXB')
clusters = fs.chain(entry['cluster'])
capacity = len(clusters) * fs.cluster_bytes
entry_off, _ = find_entry(fs, ['V_ANGEL', 'CMD00   TXB'])
print('TXB %d bytes, %d clusters, capacity %d, dir entry 0x%X'
      % (entry['size'], len(clusters), capacity, entry_off))

recs, meta = C.parse(BASE + r"\work\extract\V_ANGEL\CMD00   TXB")
chars, _ = C.load_table()
target = recs[TARGET_ID]
payload = C.encode_text(SPANISH, chars)
print('\nrecord %d: %d -> %d bytes' % (TARGET_ID, target['length'], len(payload)))
print('  JA:', target['text'])
print('  ES:', SPANISH)
print('  bytes:', payload.hex(' ').upper())
print('  decode back:', C.decode_record(payload, chars)[0])
for ch in C.ACCENTS:
    if C.accent_bytes(ch) not in payload:
        raise SystemExit('missing accent %r in test line' % ch)

recs[TARGET_ID] = dict(target, raw=payload, length=len(payload), text=SPANISH)
new_txb = C.rebuild(recs, trailing_nul=meta['trailing_nul'])
if len(new_txb) > capacity:
    raise SystemExit('record growth exceeds the cluster chain')

with open(DST, 'r+b') as fh:
    for i, c in enumerate(clusters):
        piece = new_txb[i * fs.cluster_bytes:(i + 1) * fs.cluster_bytes]
        if not piece:
            break
        fh.seek(fs.data_off + (c - 2) * fs.cluster_bytes)
        fh.write(piece + b'\x00' * (fs.cluster_bytes - len(piece)))
    fh.seek(entry_off + 28)
    fh.write(struct.pack('<I', len(new_txb)))

fs2 = fat12.Fat12(DST, BOOT)
files2 = []
fat12.walk(fs2, 0, '', files2)
entry2 = next(f for f in files2 if f['path'] == '/V_ANGEL/CMD00   TXB')
back = fs2.read_chain(entry2['cluster'], entry2['size'])
print('\nread-back size %d == %d: %s' % (entry2['size'], len(new_txb),
                                          entry2['size'] == len(new_txb)))
print('read-back bytes identical:', back == new_txb)
body = bytes(b ^ 0xFF for b in back[4:])
raw_recs = body.split(b'\x00')
print('record count preserved:', len(raw_recs) == len(recs))
print('record 0 back:', C.decode_record(raw_recs[0], chars)[0])
print('record 1 untouched:', raw_recs[1] == recs[1]['raw'])

changed_other = []
for f1, f2 in zip(files, files2):
    if f1.get('dir') or f1['path'] == '/V_ANGEL/CMD00   TXB':
        continue
    a = fs.read_chain(f1['cluster'], f1['size']) if f1['size'] else b''
    b = fs2.read_chain(f2['cluster'], f2['size']) if f2['size'] else b''
    if a != b:
        changed_other.append(f1['path'])
print('other files changed:', changed_other or 'none')

new = open(DST, 'rb').read()
diff = [i for i in range(len(src_bytes)) if src_bytes[i] != new[i]]
allowed = [(fs.data_off + (c - 2) * fs.cluster_bytes, fs.cluster_bytes)
           for c in clusters] + [(entry_off + 28, 4)]
outside = [d for d in diff if not any(a <= d < a + n for a, n in allowed)]
print('image bytes changed %d, outside TXB + size field %d' % (len(diff), len(outside)))

report = dict(source=SRC, source_sha256=SRC_SHA, patched=DST,
              patched_sha256=sha(new), font=BASE + r"\output\font\FREECG98_ES.BMP",
              target_record=TARGET_ID, spanish=SPANISH,
              payload_hex=payload.hex(' ').upper(),
              old_record_bytes=target['length'], new_record_bytes=len(payload),
              old_txb_size=entry['size'], new_txb_size=len(new_txb),
              clusters=len(clusters), capacity=capacity,
              changed_bytes=len(diff), changed_outside_allowed=len(outside),
              other_files_changed=changed_other,
              glyph_map={ch: C.accent_bytes(ch).hex().upper() for ch in C.ACCENTS})
with open(OUTDIR + r"\inject_font_report.json", 'w', encoding='utf-8') as fh:
    json.dump(report, fh, ensure_ascii=False, indent=1)
print('report -> output/test/inject_font_report.json')
print('image  ->', DST)
