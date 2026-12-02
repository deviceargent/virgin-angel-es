"""Render the engine's 8x16 glyph blobs to a PNG contact sheet (evidence only).

The blobs and their pointer tables were located in the unpacked M.EXE image:
  T1  ptr table 0xB3F0 -> glyphs 0xC174 (8)
  T2  ptr table 0xB410 -> glyphs 0xC214 (87)
  T3  ptr table 0xB5F4 -> glyphs 0xC784 (63)
Labels are drawn with T2's own ASCII glyphs (index = ascii - 0x28).
Output: evidence/font_contact.png
"""
import struct
import zlib

ENG = r"C:\Users\inmul\Documents\OpenCode Proyectos\virgin-angel-es\work\M_unpacked.bin"
OUT = r"C:\Users\inmul\Documents\OpenCode Proyectos\virgin-angel-es\evidence\font_contact.png"

d = open(ENG, 'rb').read()

T1 = (0xC174, 8)
T2 = (0xC214, 87)
T3 = (0xC784, 63)

SCALE = 4
CELL_W = 8 * SCALE + 12
CELL_H = 16 * SCALE + 10
COLS = 11


def ascii_glyph(ch):
    code = ord(ch)
    idx = None
    if 0x30 <= code <= 0x39:
        idx = code - 0x28
    elif 0x41 <= code <= 0x5A:
        idx = code - 0x28
    elif code == 0x20:
        return [0] * 16
    if idx is None or idx >= 87:
        return [0] * 16
    off = T2[0] + idx * 16
    return list(d[off:off + 16])


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(b'\x20' * (w * h))  # gray background

    def put(self, x, y, v=0):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = v

    def text(self, x, y, s, v=0):
        for ch in s:
            rows = ascii_glyph(ch)
            for r, bits in enumerate(rows):
                for b in range(8):
                    if bits & (0x80 >> b):
                        self.put(x + b, y + r, v)
            x += 8

    def blob(self, x, y, rows, v=0, scale=1):
        for r, bits in enumerate(rows):
            for b in range(8):
                if bits & (0x80 >> b):
                    for dy in range(scale):
                        for dx in range(scale):
                            self.put(x + b * scale + dx, y + r * scale + dy, v)


def write_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w:(y + 1) * cv.w]

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', cv.w, cv.h, 8, 0, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += chunk(b'IEND', b'')
    open(path, 'wb').write(png)


def sheet(glyphs, title):
    n = len(glyphs)
    rows = (n + COLS - 1) // COLS
    w = COLS * CELL_W + 90
    h = rows * CELL_H + 30
    cv = Canvas(w, h)
    cv.text(4, 4, title)
    for i in range(n):
        cx = 90 + (i % COLS) * CELL_W
        cy = 24 + (i // COLS) * CELL_H
        cv.text(cx, cy, str(i))
        cv.blob(cx, cy + 10, glyphs[i], 0, SCALE)
    return cv


def load(spec):
    start, n = spec
    return [list(d[start + i * 16: start + i * 16 + 16]) for i in range(n)]


cvs = [sheet(load(T1), 'T1'), sheet(load(T2), 'T2'), sheet(load(T3), 'T3')]
W = max(c.w for c in cvs)
H = sum(c.h for c in cvs)
out = Canvas(W, H)
y = 0
for c in cvs:
    for yy in range(c.h):
        for xx in range(c.w):
            out.put(xx, y + yy, c.px[yy * c.w + xx])
    y += c.h
write_png(OUT, out)
print('wrote', OUT, W, H)
