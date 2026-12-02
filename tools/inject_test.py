"""Minimal reversible experiment: inject ONE Spanish line into a copy of the HDI.

Never touches the source image.  Steps:
  1. copy the HDI to output/test/
  2. locate /V_ANGEL/CMD00   TXB through the validated FAT12 chain
  3. rebuild the TXB with record 0 replaced by a Spanish line of the SAME
     byte length (the record table is offset-addressed, so length must not move)
  4. write only that file's data clusters back into the copy
  5. re-open the copy, read the file back and verify:
       - the patched TXB equals the intended bytes
       - every other file has its original hash
       - only the expected image bytes changed
"""
import hashlib
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fat12
import txb_codec as C

BASE = C.BASE
SRC = r"C:\Users\inmul\Downloads\Virgin-Angel_PC-98_JA_HDI-Version\v8718_Virgin_Angel.hdi"
BOOT = 0x9400
TXB_PATH = '/V_ANGEL/CMD00   TXB'
OUTDIR = BASE + r"\output\test"
DST = OUTDIR + r"\VA_test_es.hdi"
TARGET_ID = 0
SPANISH = 'PRUEBA 0:50 OK.'      # no accents: JIS X 0208 has no accented Latin

sys.stdout.reconfigure(encoding='utf-8')
os.makedirs(OUTDIR, exist_ok=True)


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


src_sha = sha(open(SRC, 'rb').read())
print('source image sha256', src_sha)

# ---- copy -----------------------------------------------------------------
shutil.copyfile(SRC, DST)
print('copy ->', DST, os.path.getsize(DST), 'bytes')

# ---- locate the file ------------------------------------------------------
fs = fat12.Fat12(DST, BOOT)
files = []
fat12.walk(fs, 0, '', files)
entry = next(f for f in files if f['path'] == TXB_PATH)
size = entry['size']
clusters = fs.chain(entry['cluster'])
print('TXB cluster chain', len(clusters), 'clusters, size', size,
      'cluster_bytes', fs.cluster_bytes, 'problems', fs.problems)

# ---- rebuild the TXB ------------------------------------------------------
raw = fs.read_chain(entry['cluster'], size)
assert sha(raw) == sha(open(BASE + r"\work\extract\V_ANGEL\CMD00   TXB", 'rb').read()), \
    'extracted TXB copy differs from image contents'

recs, meta = C.parse(BASE + r"\work\extract\V_ANGEL\CMD00   TXB")
chars, _ = C.load_table()
target = recs[TARGET_ID]
budget = target['length']

payload = C.encode_text(SPANISH, chars)
if len(payload) > budget:
    raise SystemExit('translation needs %d bytes, budget is %d' % (len(payload), budget))
pad = b'\x81\x40' * ((budget - len(payload)) // 2)
payload += pad
payload += b'\x81\x40' if len(payload) < budget else b''
assert len(payload) == budget, (len(payload), budget)

print()
print('record %d  offset 0x%X  budget %d bytes' % (TARGET_ID, target['offset'], budget))
print('  original JA :', target['text'])
print('  original raw:', target['raw'].hex(' '))
print('  spanish     :', SPANISH)
print('  spanish raw :', payload.hex(' '))
print('  decoded back:', C.decode_record(payload.replace(b'\x81\x40', b'') , chars)[0])

recs[TARGET_ID] = dict(recs[TARGET_ID], raw=payload, text=SPANISH, length=budget)
new_txb = C.rebuild(recs, trailing_nul=meta['trailing_nul'])
assert len(new_txb) == size, (len(new_txb), size)

# sanity: every other record byte-identical
orig_recs, _ = C.parse(BASE + r"\work\extract\V_ANGEL\CMD00   TXB")
for r in recs:
    if r['id'] != TARGET_ID:
        assert r['raw'] == orig_recs[r['id']]['raw']

# ---- write back -----------------------------------------------------------
data_off = fs.data_off
chunk = fs.cluster_bytes
touched = []
with open(DST, 'r+b') as fh:
    for i, c in enumerate(clusters):
        piece = new_txb[i * chunk:(i + 1) * chunk]
        if not piece:
            break
        pos = data_off + (c - 2) * chunk
        fh.seek(pos)
        fh.write(piece)
        touched.append((c, pos, len(piece)))
print('wrote %d clusters (%d bytes)' % (len(touched), sum(t[2] for t in touched)))

# ---- verify ---------------------------------------------------------------
fs2 = fat12.Fat12(DST, BOOT)
back = fs2.read_chain(entry['cluster'], size)
print('read-back TXB identical to intended:', sha(back) == sha(new_txb))

files2 = []
fat12.walk(fs2, 0, '', files2)
changed = []
for f1, f2 in zip(files, files2):
    if f1['path'] == TXB_PATH:
        continue
    if f1.get('dir'):
        continue
    a = fs.read_chain(f1['cluster'], f1['size']) if f1['size'] else b''
    b = fs2.read_chain(f2['cluster'], f2['size']) if f2['size'] else b''
    if a != b:
        changed.append(f1['path'])
print('other files changed:', changed or 'none')

# byte-level diff of the image
orig = open(SRC, 'rb').read()
new = open(DST, 'rb').read()
assert len(orig) == len(new)
diff = [i for i in range(len(orig)) if orig[i] != new[i]]
print('image bytes changed: %d  (first 0x%X last 0x%X)' % (len(diff), diff[0], diff[-1]))
in_chain = all(any(pos <= d < pos + n for _, pos, n in touched) for d in diff)
print('all changed bytes inside the TXB clusters:', in_chain)

report = dict(source=SRC, source_sha256=src_sha, patched=DST,
              patched_sha256=sha(new), target_record=TARGET_ID,
              budget=budget, spanish=SPANISH, payload_hex=payload.hex(),
              clusters=len(clusters), changed_bytes=len(diff),
              changed_range=[diff[0], diff[-1]],
              other_files_changed=changed)
with open(OUTDIR + r"\inject_report.json", 'w', encoding='utf-8') as fh:
    json.dump(report, fh, ensure_ascii=False, indent=1)
print('report -> output/test/inject_report.json')
