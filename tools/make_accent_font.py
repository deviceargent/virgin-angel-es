"""Build FREECG98_ES.BMP: the stock DOSBox-X PC-98 font plus 16 Spanish glyphs.

Where the glyphs go (proven, see evidence/ENCODING.md and STATUS.md):
    DOSBox-X indexes the BMP by *JIS code word*: cell = (band = ten byte,
    column = ku). JIS ku 85..88 and 93..94 are empty in FREECG98.BMP and the
    game's script never uses anything above ku 81, so ku 85 is free.

    glyph index in font RAM : (band * 128 + col) * 32
    BMP pixel origin        : (col * 16, band * 16), top-down, ink = black

Shape source: the stock font's own full-width Latin (JIS ku 3) and
punctuation (JIS ku 1) cells, so accents match the game's 1-px stroke style
instead of a modern hinted TTF. Capitals are shifted down two rows to make
room for the accent; inverted marks are 180-degree rotations of ? and !.

Run:  python tools/make_accent_font.py           # build + report
      python tools/make_accent_font.py --preview # print the glyphs only
"""
import hashlib
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import txb_codec as C

BASE = C.BASE
SRC = BASE + r"\runtime\dosbox-x\bin\x64\Release\FREECG98.BMP"
OUTDIR = BASE + r"\output\font"
DST = OUTDIR + r"\FREECG98_ES.BMP"
REPORT = OUTDIR + r"\accent_font_report.json"
PREVIEW = OUTDIR + r"\accent_preview.png"

KU = C.ACCENT_KU              # 85
W = H = 2048
ROWBYTES = W // 8             # 256, 1 bpp, no padding needed


# --------------------------------------------------------------- BMP access --
def load(path):
    d = open(path, 'rb').read()
    if d[:2] != b'BM':
        raise SystemExit('not a BMP: %r' % path)
    ofs = struct.unpack_from('<I', d, 10)[0]
    w, h = struct.unpack_from('<ii', d, 18)
    planes, bpp = struct.unpack_from('<HH', d, 26)
    comp = struct.unpack_from('<I', d, 30)[0]
    if (w, h, planes, bpp, comp) != (W, H, 1, 1, 0):
        raise SystemExit('unexpected BMP layout %r' % ((w, h, planes, bpp, comp),))
    return bytearray(d), ofs


def cell_rows(d, ofs, band, col):
    """Return 16 strings of 16 chars, '#' = ink, top-down like the display."""
    out = []
    for r in range(16):
        f = ofs + (H - 1 - (band * 16 + r)) * ROWBYTES
        row = []
        for x in range(16):
            byte = d[f + (col * 16 + x) // 8]
            lit = not (byte >> (7 - ((col * 16 + x) % 8))) & 1
            row.append('#' if lit else '.')
        out.append(''.join(row))
    return out


def set_cell(d, ofs, band, col, rows):
    for r in range(16):
        f = ofs + (H - 1 - (band * 16 + r)) * ROWBYTES
        for x in range(16):
            i = f + (col * 16 + x) // 8
            bit = 1 << (7 - ((col * 16 + x) % 8))
            if rows[r][x] == '#':
                d[i] &= ~bit
            else:
                d[i] |= bit


def blank():
    return [['.'] * 16 for _ in range(16)]


def art(grid):
    return [''.join(r) for r in grid]


def put(grid, rows, dy=0, dx=0):
    for y, line in enumerate(rows):
        for x, ch in enumerate(line):
            if ch != '#':
                continue
            yy, xx = y + dy, x + dx
            if 0 <= yy < 16 and 0 <= xx < 16:
                grid[yy][xx] = '#'


def clear(grid, dy, dx, h, w):
    for y in range(dy, dy + h):
        for x in range(dx, dx + w):
            grid[y][x] = '.'


def rotate180(rows):
    return [''.join(reversed(line)) for line in reversed(rows)]


# ------------------------------------------------------------- composition --
# JIS cell for a stock glyph: ku = JIS row, band = JIS cell byte.
BASE_CELLS = {           # (band, col)
    'a': (97, 3), 'e': (101, 3), 'i': (105, 3), 'o': (111, 3),
    'u': (117, 3), 'n': (110, 3),
    'A': (65, 3), 'E': (69, 3), 'I': (73, 3), 'O': (79, 3),
    'U': (85, 3), 'N': (78, 3),
    '?': (41, 1), '!': (42, 1),
}

# acute: 1 px per row, right-to-left ascent, three rows
ACUTE_LOWER = ['.......#', '......#.', '.....#..']       # 3 rows, col 5..8
TILDE = ['.###...',                                  # rows 1..2, 7 wide
         '#...###']
DOTS = ['##..##', '##..##']                          # 6 wide, 2 tall


def lowercase(base_rows, kind):
    g = [list(r) for r in base_rows]
    if kind == 'acute':
        if base_rows[2][8] == '#' or base_rows[3][8] == '#':
            # dotted i: drop the stock dot, the accent replaces it
            g[2][8] = '.'
            g[3][8] = '.'
        put(g, ACUTE_LOWER, dy=1, dx=2)
    elif kind == 'tilde':
        put(g, TILDE, dy=1, dx=4)
    elif kind == 'diaeresis':
        put(g, DOTS, dy=1, dx=5)
    return art(g)


def uppercase(base_rows, kind):
    g = [list(r) for r in base_rows]
    body = [list(r) for r in base_rows]
    g = blank()
    put(g, art(body), dy=2)                 # rows 3..15
    if kind == 'acute':
        put(g, ['..........#.....', '.........#......', '........#.......'], dy=0)
    elif kind == 'tilde':
        put(g, TILDE, dy=0, dx=4)
    elif kind == 'diaeresis':
        put(g, DOTS, dy=0, dx=5)
    return art(g)


def build_glyphs(src_cells):
    g = {}
    for ch, base, kind in [
            ('á', 'a', 'acute'), ('é', 'e', 'acute'), ('í', 'i', 'acute'),
            ('ó', 'o', 'acute'), ('ú', 'u', 'acute'),
            ('ñ', 'n', 'tilde'), ('ü', 'u', 'diaeresis'),
            ('Á', 'A', 'acute'), ('É', 'E', 'acute'), ('Í', 'I', 'acute'),
            ('Ó', 'O', 'acute'), ('Ú', 'U', 'acute'),
            ('Ñ', 'N', 'tilde'), ('Ü', 'U', 'diaeresis')]:
        if ch.isupper():
            g[ch] = uppercase(src_cells[base], kind)
        else:
            g[ch] = lowercase(src_cells[base], kind)
    g['¿'] = rotate180(src_cells['?'])
    g['¡'] = rotate180(src_cells['!'])
    return g


def main():
    preview_only = '--preview' in sys.argv

    d, ofs = load(SRC)
    src_cells = {ch: cell_rows(d, ofs, band, col)
                 for ch, (band, col) in BASE_CELLS.items()}
    for ch, rows in src_cells.items():
        if not any('#' in r for r in rows):
            raise SystemExit('stock glyph %r is empty at %r' % (ch, BASE_CELLS[ch]))

    glyphs = build_glyphs(src_cells)
    missing = [ch for ch in C.ACCENTS if ch not in glyphs]
    if missing:
        raise SystemExit('no glyph built for %r' % missing)

    # print, for review
    order = [ch for ch in C.ACCENTS]
    for ch in order:
        print('== %r  ten %2d  sjis %s' % (ch, C.ACCENT_TEN[ch],
                                           C.accent_bytes(ch).hex().upper()))
        for line in glyphs[ch]:
            print('   ' + line)
    if preview_only:
        return

    # destination cells must be free in the stock font
    for ch in order:
        band = C.ACCENT_TEN[ch] + 0x20
        if any('#' in r for r in cell_rows(d, ofs, band, KU)):
            raise SystemExit('destination cell for %r is not empty' % ch)

    for ch in order:
        band = C.ACCENT_TEN[ch] + 0x20
        set_cell(d, ofs, band, KU, glyphs[ch])

    os.makedirs(OUTDIR, exist_ok=True)
    # the header must survive byte for byte; only pixel rows may change
    open(DST, 'wb').write(d)
    back, back_ofs = load(DST)
    for ch in order:
        band = C.ACCENT_TEN[ch] + 0x20
        if cell_rows(back, back_ofs, band, KU) != glyphs[ch]:
            raise SystemExit('read-back mismatch for %r' % ch)

    # only the 16 target bands may differ
    orig = open(SRC, 'rb').read()
    diffs = [i for i in range(len(orig)) if orig[i] != back[i]]
    print('\nchanged bytes: %d' % len(diffs))
    band_lo = (C.ACCENT_TEN[order[0]] + 0x20) * 16
    band_hi = (C.ACCENT_TEN[order[-1]] + 0x20) * 16 + 16
    lo_f = back_ofs + (H - band_hi) * ROWBYTES
    hi_f = back_ofs + (H - band_lo) * ROWBYTES
    outside = [i for i in diffs if not (lo_f <= i < hi_f)]
    print('changed bytes outside ku%d ten %d..%d bands: %d'
          % (KU, C.ACCENT_TEN[order[0]], C.ACCENT_TEN[order[-1]], len(outside)))
    if outside:
        raise SystemExit('unexpected bytes changed outside the accent cells')

    # preview strip, 4x, white on black
    from PIL import Image, ImageDraw
    pad = 4
    scale = 4
    im = Image.new('RGB', ((16 * 2 + pad) * 8 * scale, (16 + pad) * 2 * scale + 4), (24, 24, 24))
    px = im.load()
    for i, ch in enumerate(order):
        cx = (i % 8) * (16 + pad) * scale
        cy = (i // 8) * (16 + pad) * scale
        for y in range(16):
            for x in range(16):
                if glyphs[ch][y][x] == '#':
                    for yy in range(scale):
                        for xx in range(scale):
                            px[cx + x * scale + xx, cy + y * scale + yy] = (255, 255, 255)
    im.save(PREVIEW)

    report = dict(
        source=SRC, source_sha256=hashlib.sha256(orig).hexdigest().upper(),
        output=DST, output_sha256=hashlib.sha256(bytes(back)).hexdigest().upper(),
        ku=KU, changed_bytes=len(diffs),
        glyphs=[dict(char=ch, ten=C.ACCENT_TEN[ch],
                     band=C.ACCENT_TEN[ch] + 0x20, col=KU,
                     sjis=C.accent_bytes(ch).hex().upper()) for ch in order],
        preview=PREVIEW,
    )
    with open(REPORT, 'w', encoding='utf-8') as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print('wrote', DST)
    print('wrote', PREVIEW)
    print('report', REPORT)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
