"""Try bit/row transforms when matching screen glyphs against FREECG98.BMP."""
import sys
from PIL import Image

BASE = r'C:\Users\inmul\Documents\OpenCode Proyectos\virgin-angel-es'
FONT = BASE + r'\runtime\dosbox-x\bin\x64\Release\FREECG98.BMP'
SHOTS = [BASE + r'\evidence\shot_original_first_scene.png',
         BASE + r'\evidence\shot_patched_varlen.png']
sys.stdout.reconfigure(encoding='utf-8')

font = Image.open(FONT).convert('1')


def cell_bits(cx, cy):
    t = font.crop((cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16))
    return [[1 if t.getpixel((x, y)) == 0 else 0 for x in range(16)] for y in range(16)]


def transforms(g):
    def vf(a): return a[::-1]
    def hf(a): return [row[::-1] for row in a]
    out = {}
    out['id'] = g
    out['vflip'] = vf(g)
    out['hflip'] = hf(g)
    out['both'] = hf(vf(g))
    return out


tables = {'id': {}, 'vflip': {}, 'hflip': {}, 'both': {}}
for cy in range(128):
    for cx in range(128):
        g = cell_bits(cx, cy)
        if not any(any(r) for r in g):
            continue
        for k, t in transforms(g).items():
            tables[k].setdefault(tuple(tuple(r) for r in t), []).append(cy * 128 + cx)

for shot_path in SHOTS:
    shot = Image.open(shot_path).convert('L')
    pix = shot.load()
    W, H = shot.size
    thr = 110
    print('\n==', shot_path.split('\\')[-1], shot.size)
    for y0 in range(300, 400):
        counts = {}
        for x0 in range(30, W - 16):
            tile = tuple(tuple(1 if pix[x0 + x, y0 + y] > thr else 0 for x in range(16))
                         for y in range(16))
            s = sum(map(sum, tile))
            if not (8 <= s <= 220):
                continue
            for k, tab in tables.items():
                if tile in tab:
                    counts[k] = counts.get(k, 0) + 1
        if counts and sum(counts.values()) > 3:
            print('  y=%3d  %s' % (y0, counts))
