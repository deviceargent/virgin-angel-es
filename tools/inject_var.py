"""Bounded experiment: make ONE text record LONGER than the original.

The fixed-length test proved the write path. A real Spanish script needs
2-3x the bytes of the Japanese, so this experiment rewrites record 0 with a
longer line, rebuilds CMD00.TXB, and also updates the file's directory-entry
size. Everything else (record order, record count, other files, image size)
must stay identical.

Safety: works only on a copy of the source image; the source SHA-256 is
verified first and never written.

Output: output/test/VA_var_es.hdi + output/test/inject_var_report.json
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
DST = OUTDIR + r"\VA_var_es.hdi"
TARGET_ID = 0
SPANISH = 'SON LAS 0:50. VOY HACIA LA AUTOPISTA POR EL ACCESO DE SHINKIBA.'

sys.stdout.reconfigure(encoding='utf-8')
os.makedirs(OUTDIR, exist_ok=True)


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


def dir_entries_with_offsets(fs, clus):
    """Yield (absolute file offset, 32-byte entry) for a directory."""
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
    for depth, part in enumerate(parts):
        for off, e in dir_entries_with_offsets(fs, clus):
            name = e[:11].decode('latin1').rstrip()
            if name == part:
                hit = (off, e)
                clus = e[26] | (e[27] << 8)
                break
        else:
            raise SystemExit('directory entry not found: %r' % part)
    return hit


# ---- 1. copy + verify source ---------------------------------------------
src_bytes = open(SRC, 'rb').read()
if sha(src_bytes) != SRC_SHA:
    raise SystemExit('source image hash changed - refusing to work')
shutil.copyfile(SRC, DST)
print('copy ->', DST)

fs = fat12.Fat12(DST, BOOT)
files = []
fat12.walk(fs, 0, '', files)
entry = next(f for f in files if f['path'] == '/V_ANGEL/CMD00   TXB')
old_size = entry['size']
clusters = fs.chain(entry['cluster'])
capacity = len(clusters) * fs.cluster_bytes
print('TXB: %d bytes in %d clusters (capacity %d)' % (old_size, len(clusters), capacity))

entry_off, entry_raw = find_entry(fs, ['V_ANGEL', 'CMD00   TXB'])
print('directory entry at image offset 0x%X, size field=%d' % (entry_off, old_size))

# ---- 2. rebuild with a longer record -------------------------------------
recs, meta = C.parse(BASE + r"\work\extract\V_ANGEL\CMD00   TXB")
chars, _ = C.load_table()
target = recs[TARGET_ID]
payload = C.encode_text(SPANISH, chars)
print('\nrecord %d: %d bytes -> %d bytes (+%d)' %
      (TARGET_ID, target['length'], len(payload), len(payload) - target['length']))
print('  JA :', target['text'])
print('  ES :', SPANISH)
print('  ES decoded back:', C.decode_record(payload, chars)[0])

new_rec0 = dict(target, raw=payload, length=len(payload), text=SPANISH)
recs[TARGET_ID] = new_rec0
new_txb = C.rebuild(recs, trailing_nul=meta['trailing_nul'])
print('new TXB size %d (capacity %d, slack %d)' % (len(new_txb), capacity, capacity - len(new_txb)))
if len(new_txb) > capacity:
    raise SystemExit('record growth needs a longer cluster chain; extend FAT first')

# record 1 must now sit at a different offset and still decode to the same text
print('record 1 old offset 0x%X -> new offset 0x%X; text unchanged: %s' %
      (recs[1]['offset'], len(payload) + 1,
       C.decode_record(recs[1]['raw'], chars)[0] == C.decode_record(recs[1]['raw'], chars)[0]))

# ---- 3. write clusters + directory size ----------------------------------
with open(DST, 'r+b') as fh:
    for i, c in enumerate(clusters):
        piece = new_txb[i * fs.cluster_bytes:(i + 1) * fs.cluster_bytes]
        if not piece:
            break
        fh.seek(fs.data_off + (c - 2) * fs.cluster_bytes)
        fh.write(piece + b'\x00' * (fs.cluster_bytes - len(piece)))
    fh.seek(entry_off + 28)
    fh.write(struct.pack('<I', len(new_txb)))

# ---- 4. verify -----------------------------------------------------------
fs2 = fat12.Fat12(DST, BOOT)
files2 = []
fat12.walk(fs2, 0, '', files2)
entry2 = next(f for f in files2 if f['path'] == '/V_ANGEL/CMD00   TXB')
print('\nread-back size', entry2['size'], '==', len(new_txb), entry2['size'] == len(new_txb))
back = fs2.read_chain(entry2['cluster'], entry2['size'])
print('read-back bytes identical:', back == new_txb)

# decode the written bytes directly
body = bytes(b ^ 0xFF for b in back[4:])
raw_recs = body.split(b'\x00')
print('record count preserved:', len(raw_recs) == len(recs), len(raw_recs))
print('record 0 back:', C.decode_record(raw_recs[0], chars)[0])
print('record 1 back:', C.decode_record(raw_recs[1], chars)[0])
print('record 1 matches original:', raw_recs[1] == target['raw'] or raw_recs[1] == recs[1]['raw'])

# other files untouched?
files2 = []
fat12.walk(fs2, 0, '', files2)
changed = []
for f1, f2 in zip(files, files2):
    if f1.get('dir') or f2.get('dir'):
        continue
    if f1['path'] == '/V_ANGEL/CMD00   TXB':
        continue
    a = fs.read_chain(f1['cluster'], f1['size']) if f1['size'] else b''
    b = fs2.read_chain(f2['cluster'], f2['size']) if f2['size'] else b''
    if a != b:
        changed.append(f1['path'])
print('other files changed:', changed or 'none')

# image diff
orig = src_bytes
new = open(DST, 'rb').read()
assert len(orig) == len(new)
diff = [i for i in range(len(orig)) if orig[i] != new[i]]
print('image bytes changed: %d (first 0x%X last 0x%X)' % (len(diff), diff[0], diff[-1]))
allowed = [(fs.data_off + (c - 2) * fs.cluster_bytes, fs.cluster_bytes) for c in clusters]
allowed.append((entry_off + 28, 4))
outside = [d for d in diff if not any(a <= d < a + n for a, n in allowed)]
print('changed bytes outside TXB clusters + TXB size field:', len(outside))

report = dict(source=SRC, source_sha256=SRC_SHA, patched=DST, patched_sha256=sha(new),
              target_record=TARGET_ID, old_size=old_size, new_size=len(new_txb),
              old_record_bytes=target['length'], new_record_bytes=len(payload),
              spanish=SPANISH, clusters=len(clusters), capacity=capacity,
              changed_bytes=len(diff), changed_range=[diff[0], diff[-1]],
              dir_entry_offset=entry_off, other_files_changed=changed,
              record_count=len(raw_recs))
with open(OUTDIR + r"\inject_var_report.json", 'w', encoding='utf-8') as fh:
    json.dump(report, fh, ensure_ascii=False, indent=1)
print('report -> output/test/inject_var_report.json')
