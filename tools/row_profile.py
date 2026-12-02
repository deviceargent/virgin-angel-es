"""Row/column profile of glyph matches, to find the text grid."""
import sys
from PIL import Image

BASE = r'C:\Users\inmul\Documents\OpenCode Proyectos\virgin-angel-es'
FONT = BASE + r'\runtime\dosbox-x\bin\x64\Release\FREECG98.BMP'
SHOT = BASE + r'\evidence\shot_original_first_scene.png'
sys.stdout.reconfigure(encoding='utf-8')

font = Image.open(FONT).convert('1')
cells = {}
for cy in range(128):
    for cx in range(128):
        t = font.crop((cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16))
        bits = tuple(1 if t.getpixel((x, y)) == 0 else 0 for y in range(16) for x in range(16))
        if any(bits):
            cells.setdefault(bits, []).append(cy * 128 + cx)

shot = Image.open(SHOT).convert('L')
pix = shot.load()
W, H = shot.size
thr = 110


def bits_at(x0, y0, w=16):
    return tuple(1 if pix[x0 + x, y0 + y] > thr else 0 for y in range(16) for x in range(w))


print('y   matches  sample cells')
for y0 in range(300, 400):
    found = []
    for x0 in range(30, 600):
        b = bits_at(x0, y0)
        s = sum(b)
        if 8 <= s <= 200 and b in cells:
            found.append((x0, cells[b]))
    if found:
        print('%3d  %3d      %s' % (y0, len(found), found[:6]))
