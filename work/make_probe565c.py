"""Probe C: Japanese text (known-good rendering) with four different endings,
plus one long full-width Spanish line to check pitch independent of content.

  rec 4  あああ + 81 44 + 5C 65   marker after a full-width period
  rec 5  あああ + 3F              `」` through the slot table
  rec 6  あああ + A5 + 5C 65      marker after a 1-byte slot
  rec 8  long Spanish + 5C 65     pitch check on a 20-char line
"""
import hashlib
import os
import shutil
import struct
import sys
sys.stdout.reconfigure(encoding='utf-8')

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import fat12
import txb_codec as C
from import_txb import BOOT, SRC, SRC_SHA, TXB_PATH, find_entry

OUT = os.path.join(ROOT, 'output', 'test', 'VA_probe565c.hdi')
A = bytes.fromhex('82a0') * 3           # あああ
DOT = bytes.fromhex('8144')             # ．
SP = b'\xa5'

REPLACE = {
    4: A + DOT + b'\x5c\x65',
    5: A + b'\x3f',
    6: A + SP + b'\x5c\x65',
    8: C.encode_text('Vaya forma de avisarme', C.load_table()[0]) + b'\x5c\x65',
}

src = open(SRC, 'rb').read()
if hashlib.sha256(src).hexdigest().upper() != SRC_SHA:
    raise SystemExit('source image hash changed')

recs, meta = C.parse(os.path.join(HERE, 'extract', 'V_ANGEL', 'CMD00   TXB'))
chars, _ = C.load_table()

final = []
for r in recs:
    raw = REPLACE.get(r['id'])
    if raw is None:
        final.append(r)
        continue
    final.append(dict(r, raw=raw, length=len(raw), kind='texto',
                      text=C.decode_record(raw, chars)[0], flags=[],
                      unknown=[]))

txb = C.rebuild(final, trailing_nul=meta['trailing_nul'])
print('TXB %d -> %d bytes' % (106376, len(txb)))
for k, v in REPLACE.items():
    print('  rec %d -> %s | %r' % (k, v.hex(' '), C.decode_record(v, chars)[0]))

shutil.copyfile(SRC, OUT)
fs = fat12.Fat12RW(OUT, BOOT)
files = []
fat12.walk(fs, 0, '', files)
entry = next(f for f in files if f['path'] == TXB_PATH)
clusters = fs.chain(entry['cluster'])
entry_off, _ = find_entry(fs, ['V_ANGEL', 'CMD00   TXB'])
need_total = -(-len(txb) // fs.cluster_bytes)
if need_total > len(clusters):
    fs.extend(clusters[-1], need_total - len(clusters))
    clusters = fs.chain(entry['cluster'])
for i, c in enumerate(clusters):
    piece = txb[i * fs.cluster_bytes:(i + 1) * fs.cluster_bytes]
    if not piece:
        break
    fs.f.seek(fs.data_off + (c - 2) * fs.cluster_bytes)
    fs.f.write(piece + b'\x00' * (fs.cluster_bytes - len(piece)))
fs.f.seek(entry_off + 28)
fs.f.write(struct.pack('<I', len(txb)))
fs.f.close()

fs2 = fat12.Fat12(OUT, BOOT)
back = fs2.read_chain(entry['cluster'], len(txb))
print('read-back identical', back == txb, 'problems', fs2.problems)
print('image ->', OUT)
