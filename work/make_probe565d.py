"""Probe D: the exact Spanish line that rendered `¥e`, with three endings side
by side on page 3 (records 8, 9, 10). Same text length, same page, same font.

  rec 8   text + 5C 65         current ending (known to render  ¥e)
  rec 9   text + 3F            `」` slot
  rec 10  text + A5 + 5C 65    space slot before the marker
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

OUT = os.path.join(ROOT, 'output', 'test', 'VA_probe565d.hdi')

src = open(SRC, 'rb').read()
if hashlib.sha256(src).hexdigest().upper() != SRC_SHA:
    raise SystemExit('source image hash changed')

recs, meta = C.parse(os.path.join(HERE, 'extract', 'V_ANGEL', 'CMD00   TXB'))
chars, _ = C.load_table()

base = C.encode_text('Vaya forma de avisarme', chars)
REPLACE = {
    8: base + b'\x5c\x65',
    9: base + b'\x3f',
    10: base + b'\xa5' + b'\x5c\x65',
}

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
    print('  rec %d -> %d bytes | %r' % (k, len(v), C.decode_record(v, chars)[0]))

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
