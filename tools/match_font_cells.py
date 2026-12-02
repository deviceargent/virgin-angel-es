"""Identify ANEX86 font cells by matching glyphs seen on screen.

Loads a DOSBox-X screenshot, extracts 16x16 tiles, and looks each tile up in
FREECG98.BMP (2048x2048, 1bpp, 128x128 cells of 16x16).  A tile that matches a
font cell exactly tells us which cell the game used for a character whose text
we already know (the decoded TXB line), which reveals the cell numbering.
"""
import sys

from PIL import Image

BASE = r'C:\Users\inmul\Documents\OpenCode Proyectos\virgin-angel-es'
FONT = BASE + r'\runtime\dosbox-x\bin\x64\Release\FREECG98.BMP'
SHOT = BASE + r'\evidence\shot_original_first_scene.png'

sys.stdout.reconfigure(encoding='utf-8')

# ---- font cells as 16x16 bit rows ----------------------------------------
font = Image.open(FONT).convert('1')
FW, FH = font.size
CELLW, CELLH = 16, 16
COLS, ROWS = FW // CELLW, FH // CELLH
print('font %dx%d -> %d x %d cells' % (FW, FH, COLS, ROWS))

cells = {}
for cy in range(ROWS):
    for cx in range(COLS):
        tile = font.crop((cx * CELLW, cy * CELLH, cx * CELLW + CELLW, cy * CELLH + CELLH))
        # Image.convert('1') maps black(ink) -> 0, white -> 255 with default dither
        bits = tuple(1 if tile.getpixel((x, y)) == 0 else 0
                     for y in range(CELLH) for x in range(CELLW))
        if any(bits):
            cells.setdefault(bits, []).append(cy * COLS + cx)

print('distinct non-empty glyph bitmaps:', len(cells),
      'total non-empty cells:', sum(len(v) for v in cells.values()))

# ---- screenshot ----------------------------------------------------------
shot = Image.open(SHOT).convert('L')
print('screenshot', shot.size)
W, H = shot.size

# text is light on dark; binarise by luminance
thr = 110
pix = shot.load()


def tile_bits(x0, y0):
    out = []
    for y in range(CELLH):
        for x in range(CELLW):
            out.append(1 if pix[x0 + x, y0 + y] > thr else 0)
    return tuple(out)


hits = []
for y0 in range(300, 400):
    for x0 in range(8, W - 16):
        bits = tile_bits(x0, y0)
        if sum(bits) < 8:
            continue
        idxs = cells.get(bits)
        if idxs:
            hits.append((x0, y0, idxs))

print('exact glyph hits:', len(hits))
for x0, y0, idxs in hits[:40]:
    print('  screen (%3d,%3d) -> cell %s' % (x0, y0, idxs))
