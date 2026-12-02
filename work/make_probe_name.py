"""Probe F: does a long name force the first text record onto a new line?

  page 2: name KENZO  (5 chars / 10 bytes) + 10-char text
  page 3: name AB     (2 chars /  4 bytes) + 10-char text

If the engine merges on page 3 but not on page 2, the line budget after a name
is byte based with a threshold near 8 bytes (4 full-width characters).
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

OUT = os.path.join(ROOT, 'output', 'test', 'VA_probe_name2.hdi')

src = open(SRC, 'rb').read()
if hashlib.sha256(src).hexdigest().upper() != SRC_SHA:
    raise SystemExit('source image hash changed')

recs, meta = C.parse(os.path.join(HERE, 'extract', 'V_ANGEL', 'CMD00   TXB'))
chars, _ = C.load_table()


def name_rec(text):
    return b'\x13' + C.encode_text(text, chars)


def text_rec(text):
    return C.encode_text(text, chars)


REPLACE = {
    3: name_rec('MURAKUMO'),
    4: text_rec('ABCDEFGHIJK'),
    8: name_rec('MURAKUMO'),
    9: text_rec('KLMNOPQRSTUV'),
}

final = []
for r in recs:
    raw = REPLACE.get(r['id'])
    if raw is None:
        final.append(r)
        continue
    kind = 'nombre' if r['id'] in (3, 8) else 'texto'
    final.append(dict(r, raw=raw, length=len(raw), kind=kind,
                      text=C.decode_record(raw, chars)[0],
                      speaker=C.decode_record(raw, chars)[1], flags=[],
                      unknown=[]))

txb = C.rebuild(final, trailing_nul=meta['trailing_nul'])
print('TXB %d -> %d bytes' % (106376, len(txb)))
for k, v in REPLACE.items():
    print('  rec %d -> %s (%d bytes)' % (k, v.hex(' '), len(v)))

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
print('read-back identical', fs2.read_chain(entry['cluster'], len(txb)) == txb,
      'problems', fs2.problems)
print('image ->', OUT)
