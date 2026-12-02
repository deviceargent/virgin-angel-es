"""Dump the engine's T3 glyph blob (63 glyphs, 8x16) as compact ASCII art.

T3 pointer table 0xB5F4 -> glyphs at 0xC784 in work/M_unpacked.bin.
Printed 8 glyphs per band so the whole bank fits on one screen.
"""
import sys

ENG = r"C:\Users\inmul\Documents\OpenCode Proyectos\virgin-angel-es\work\M_unpacked.bin"
START = 0xC784
COUNT = 63

sys.stdout.reconfigure(encoding='utf-8')
d = open(ENG, 'rb').read()


def rows(i):
    off = START + i * 16
    return d[off:off + 16]


for band in range(0, COUNT, 8):
    idxs = list(range(band, min(band + 8, COUNT)))
    print(' '.join('%8d' % i for i in idxs))
    for r in range(16):
        cells = []
        for i in idxs:
            b = rows(i)[r]
            cells.append(''.join('#' if b & (0x80 >> k) else '.' for k in range(8)))
        print(' '.join(cells))
    print()
