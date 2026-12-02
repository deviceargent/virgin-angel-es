"""Read-only probe #2: constrain FAT layout from the known root dir offset."""
import itertools
import struct

PATH = r"C:\Users\inmul\Downloads\Virgin-Angel_PC-98_JA_HDI-Version\v8718_Virgin_Angel.hdi"
ROOT = 0xB800


def fat12_next(fat, c):
    off = c + c // 2
    if off + 1 >= len(fat):
        return None
    v = fat[off] | (fat[off + 1] << 8)
    return (v >> 4) if (c & 1) else (v & 0xFFF)


def chain(fat, c, limit=200000):
    seen = set()
    out = []
    while 2 <= c < 0xFF8:
        if c in seen:
            return out, 'loop'
        seen.add(c)
        out.append(c)
        c = fat12_next(fat, c)
        if c is None:
            return out, 'oob'
        if len(out) > limit:
            return out, 'too-long'
    return out, 'eoc' if c == 0xFFF else 'bad-end-%x' % c


d = open(PATH, 'rb').read()
cands = []
for boot in (0x1000, 0x1200, 0x1400, 0x1600, 0x1800):
    for bps in (256, 512, 1024, 2048):
        for spc in (1, 2, 4, 8, 16, 32, 64):
            for rsvd in range(0, 64):
                for nfats in (1, 2):
                    for roots in (112, 224, 240, 512):
                        meta = rsvd + nfats * 200  # upper bound skip
                        # solve fatsz from exact root offset
                        rest = ROOT - boot - roots * 32
                        if rest <= 0:
                            continue
                        sectors = rest // bps
                        if rest % bps:
                            continue
                        if sectors <= rsvd:
                            continue
                        if (sectors - rsvd) % nfats:
                            continue
                        fatsz = (sectors - rsvd) // nfats
                        if not (1 <= fatsz <= 512):
                            continue
                        fat_off = boot + rsvd * bps
                        fat = d[fat_off:fat_off + fatsz * bps]
                        if len(fat) < 64:
                            continue
                        f0 = fat12_next(fat, 0)
                        if f0 is None or (f0 & 0xFF0) not in (0xF00, 0xFC0, 0xFD0, 0xFE0, 0xFF0):
                            continue
                        ch, end = chain(fat, 2)
                        clus = bps * spc
                        nbytes = len(ch) * clus
                        data_off = ROOT + roots * 32
                        first = d[data_off + (2 - 2) * clus: data_off + (2 - 2) * clus + 16]
                        cands.append((boot, bps, spc, rsvd, nfats, roots, fatsz, end, len(ch), nbytes,
                                      data_off, first.hex(' '), fat[0:4].hex(' ')))

for c in cands:
    print(c)
print('total', len(cands))
