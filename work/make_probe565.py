"""Build a probe image: one page of four records that differ only in the bytes
immediately before 5C 65, plus one that uses the `」` slot directly.

Records (page 1):
  p0  82 5F  a5        5C 65     small slot before marker
  p1  82 5F 82 60      5C 65     two-byte char before marker
  p2  82 5F 82 60 81 44 5C 65    the failing Spanish shape
  p3  82 5F 82 60 81 44 3F       `」` through the 90-slot table

Then a page flush (0x12) and the untouched rest of the script.
"""
import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import fat12
import txb_codec as C
from import_txb import BOOT, SRC, SRC_SHA, TXB_PATH, find_entry

OUT = os.path.join(ROOT, 'output', 'test', 'VA_probe565.hdi')

PROBES = [
    ('p0 slot before', bytes.fromhex('825fa5') + b'\x5c\x65'),
    ('p1 2byte before', bytes.fromhex('825f8260') + b'\x5c\x65'),
    ('p2 bug case', bytes.fromhex('825f82608144') + b'\x5c\x65'),
    ('p3 slot 3F', bytes.fromhex('825f82608144') + b'\x3f'),
]

src = open(SRC, 'rb').read()
if hashlib.sha256(src).hexdigest().upper() != SRC_SHA:
    raise SystemExit('source image hash changed')

recs, meta = C.parse(os.path.join(HERE, 'extract', 'V_ANGEL', 'CMD00   TXB'))
chars, _ = C.load_table()

final = []
for name, raw in PROBES:
    final.append(dict(id=None, raw=raw, length=len(raw), kind='texto',
                      text=C.decode_record(raw, chars)[0], flags=[], unknown=[]))
final.append(dict(id=None, raw=b'\x12', length=1, kind='salto', text='\n',
                  flags=['break'], unknown=[]))
final.extend(recs[2:])

txb = C.rebuild(final, trailing_nul=meta['trailing_nul'])
print('TXB %d -> %d bytes, records %d' % (106376, len(txb), len(final)))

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

# verify
fs2 = fat12.Fat12(OUT, BOOT)
back = fs2.read_chain(entry['cluster'], len(txb))
print('read-back identical', back == txb, 'problems', fs2.problems)
print('image ->', OUT)
