"""Translate the M.EXE prologue (two NUL-terminated SJIS blocks) in place.

Both blocks are stored *verbatim* inside the EXEPACK file, identical to the
unpacked image with a constant +25 byte file offset:

  block A  dump 0xAC19  16 lines  (intro narration)
  block B  dump 0xBD51   6 lines  (continuation)

Each block is located in M.EXE by its exact byte sequence (the packed file does
not keep the same offset for both).

Each line is replaced by its Spanish text, encoded as Shift-JIS full-width
pairs (accent glyphs EB40-EB4F) and padded with U+3000 so the byte length of
every line, and therefore every following offset, stays exactly the same.

No length growth is possible here: the packed image after the blocks is binary
code, so the budget per line is floor(original_bytes / 2) characters.
"""
import argparse
import hashlib
import os
import shutil
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import fat12
import txb_codec as C
from import_txb import BOOT, SRC, SRC_SHA

M_EXE_IN_IMAGE = '/V_ANGEL/M       EXE'
M_EXE = os.path.join(ROOT, 'work', 'extract', 'V_ANGEL', 'M       EXE')
UNPACKED = os.path.join(ROOT, 'work', 'M_unpacked.bin')
PATCHED_EXE = os.path.join(ROOT, 'work', 'M_es.exe')

BLOCKS = [
    dict(dump=0xAC19, lines=[
        'Año 2080. Tokio tiene problemas.',
        'Mafias en aumento:',
        'Terrorismo del plan Uróboros',
        'como válvula de escape',
        'Sombras de la tecnología',
        'Cirugía prohibida:',
        'En órganos como testículos',
        'seres modificados para secretarla',
        'absorben la droga con sexo.',
        'droga sexual.',
        'Secuestros y trata',
        'esclavos sexuales:',
        'Para atajar estos problemas,',
        'el gobierno creó una fuerza de',
        'élite independiente',
        '“Toan”, policía.',
    ]),
    dict(dump=0xBD51, lines=[
        'Policía y mafia',
        '“Sexo libre”',
        '“Biodroga”',
        'Droga en auge:',
        'muy caro.',
        'Y así nació.',
    ]),
]


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


def encode_sjis(text):
    """Full-width Shift-JIS pairs only: the prologue has no 1-byte slot table."""
    s = C.to_fullwidth(text)
    out = bytearray()
    for ch in s:
        acc = C.accent_bytes(ch)
        if acc is not None:
            out += acc
            continue
        enc = ch.encode('cp932')
        if len(enc) != 2:
            raise ValueError('%r encodes to %d bytes (%s)'
                             % (ch, len(enc), enc.hex()))
        out += enc
    return bytes(out)


def read_block(dump, start, count):
    lines = []
    pos = start
    for _ in range(count):
        end = dump.index(0, pos)
        lines.append(dump[pos:end])
        pos = end + 1
    return lines, pos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default=SRC,
                    help='image to patch (default: the original HDI)')
    ap.add_argument('--out', default=os.path.join(ROOT, 'output', 'test',
                                                  'VA_prologo_es.hdi'),
                    help='output image')
    args = ap.parse_args()
    dump = open(UNPACKED, 'rb').read()
    exe = open(M_EXE, 'rb').read()
    patched = bytearray(exe)
    total_changed = 0
    spans = []

    for blk in BLOCKS:
        jp, end = read_block(dump, blk['dump'], len(blk['lines']))
        raw = dump[blk['dump']:end]
        occurrences = []
        pos = exe.find(raw)
        while pos >= 0:
            occurrences.append(pos)
            pos = exe.find(raw, pos + 1)
        if len(occurrences) != 1:
            raise SystemExit('block at dump 0x%05X found %d times in M.EXE'
                             % (blk['dump'], len(occurrences)))
        off = occurrences[0]

        out = bytearray()
        print('block 0x%05X (%d lines, %d bytes)'
              % (blk['dump'], len(jp), len(raw)))
        for i, (text, orig) in enumerate(zip(blk['lines'], jp)):
            enc = encode_sjis(text)
            limit = len(orig)
            if len(enc) > limit:
                raise SystemExit('line %d over budget: %d > %d (%r)'
                                 % (i, len(enc), limit, text))
            pad = b'\x81\x40' * ((limit - len(enc)) // 2)
            if (limit - len(enc)) % 2:
                raise ValueError('odd budget on line %d' % i)
            out += enc + pad + b'\x00'
            print('  %2d %3d/%3d bytes  %r' % (i, len(enc), limit, text))
        if len(out) != len(raw):
            raise SystemExit('rebuilt block length changed')

        patched[off:off + len(out)] = out
        spans.append((off, off + len(out)))
        total_changed += sum(1 for a, b in zip(raw, out) if a != b)

    open(PATCHED_EXE, 'wb').write(patched)
    print('\nwrote %s (%d bytes, %d changed inside M.EXE)'
          % (PATCHED_EXE, len(patched), total_changed))

    # ---- put it inside a copy of the image --------------------------------
    src = open(args.base, 'rb').read()
    if os.path.abspath(args.base) == os.path.abspath(SRC) and sha(src) != SRC_SHA:
        raise SystemExit('source image hash changed')
    out_img = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_img), exist_ok=True)
    shutil.copyfile(args.base, out_img)

    fs = fat12.Fat12RW(out_img, BOOT)
    files = []
    fat12.walk(fs, 0, '', files)
    entry = next(f for f in files if f['path'] == M_EXE_IN_IMAGE)
    if entry['size'] != len(patched):
        raise SystemExit('M.EXE size changed: %d != %d'
                         % (entry['size'], len(patched)))
    clusters = fs.chain(entry['cluster'])
    data = bytes(patched)
    for i, c in enumerate(clusters):
        piece = data[i * fs.cluster_bytes:(i + 1) * fs.cluster_bytes]
        if not piece:
            break
        fs.f.seek(fs.data_off + (c - 2) * fs.cluster_bytes)
        fs.f.write(piece + b'\x00' * (fs.cluster_bytes - len(piece)))
    fs.f.close()

    # ---- verification -----------------------------------------------------
    fs2 = fat12.Fat12(out_img, BOOT)
    files2 = []
    fat12.walk(fs2, 0, '', files2)
    entry2 = next(f for f in files2 if f['path'] == M_EXE_IN_IMAGE)
    back = fs2.read_chain(entry2['cluster'], entry2['size'])
    print('read-back identical:', back == data)

    new = open(out_img, 'rb').read()
    diff = [i for i in range(len(src)) if src[i] != new[i]]
    allowed = [(fs.data_off + (c - 2) * fs.cluster_bytes, fs.cluster_bytes)
               for c in clusters]
    outside = [d for d in diff if not any(a <= d < a + n for a, n in allowed)]
    print('image bytes changed %d, outside M.EXE clusters %d'
          % (len(diff), len(outside)))
    print('image ->', out_img)
    print('image sha256', sha(new))


if __name__ == '__main__':
    main()
