"""Align the screenshot's text grid and map known characters to font cells."""
import sys
from PIL import Image

BASE = r'C:\Users\inmul\Documents\OpenCode Proyectos\virgin-angel-es'
FONT = BASE + r'\runtime\dosbox-x\bin\x64\Release\FREECG98.BMP'
SHOT = BASE + r'\evidence\shot_original_first_scene.png'
sys.stdout.reconfigure(encoding='utf-8')

font = Image.open(FONT).convert('1')
FW, FH = font.size
cells = {}
for cy in range(FH // 16):
    for cx in range(FW // 16):
        t = font.crop((cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16))
        bits = tuple(1 if t.getpixel((x, y)) == 0 else 0 for y in range(16) for x in range(16))
        if any(bits):
            cells.setdefault(bits, []).append(cy * 128 + cx)

shot = Image.open(SHOT).convert('L')
pix = shot.load()
W, H = shot.size
thr = 110


def bits_at(x0, y0):
    return tuple(1 if pix[x0 + x, y0 + y] > thr else 0 for y in range(16) for x in range(16))


best = []
for base in range(16):
    for y0 in range(320, 370):
        hits = 0
        for x0 in range(base, W - 16, 16):
            b = bits_at(x0, y0)
            if sum(b) >= 6 and b in cells:
                hits += 1
        if hits >= 8:
            best.append((hits, base, y0))
best.sort(reverse=True)
print('best alignments (hits, x_base, y):', best[:6])

if best:
    hits, base, y0 = best[0]
    print('\nalignment x=%d, y=%d, %d matches' % (base, y0, hits))
    line = []
    for x0 in range(base, W - 16, 16):
        b = bits_at(x0, y0)
        line.append((x0, cells.get(b, [])))
    for x0, idxs in line[:30]:
        print('  x=%3d -> %s' % (x0, idxs))
