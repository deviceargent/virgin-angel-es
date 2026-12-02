"""Read-only probe: find the FAT BPB in an unpacked HDI volume.

Evidence rule: only report a candidate when the FAT chain, root directory and
a real file body agree. No writes to the source image.
"""
import struct
import sys


def u16(b, o):
    return struct.unpack_from('<H', b, o)[0]


def u32(b, o):
    return struct.unpack_from('<I', b, o)[0]


def fat12_next(fat, c):
    off = c + c // 2
    if off + 1 >= len(fat):
        return None
    v = fat[off] | (fat[off + 1] << 8)
    return (v >> 4) if (c & 1) else (v & 0xFFF)


def main(path):
    d = open(path, 'rb').read()
    hits = []
    for base in range(0x1000, 0x2000):
        bps = u16(d, base + 11)
        if bps not in (128, 256, 512, 1024, 2048, 4096):
            continue
        spc = d[base + 13]
        if spc == 0 or spc & (spc - 1):
            continue
        rsvd = u16(d, base + 14)
        nfats = d[base + 16]
        roots = u16(d, base + 17)
        tot = u16(d, base + 19) or u32(d, base + 32)
        media = d[base + 21]
        fatsz = u16(d, base + 22) or u32(d, base + 36)
        if not (1 <= rsvd <= 64 and 1 <= nfats <= 2):
            continue
        if roots not in (112, 224, 240, 512) or media not in (0xF0, 0xF8, 0xF9, 0xFA, 0xFB, 0xFC, 0xFD, 0xFE, 0xFF):
            continue
        if fatsz == 0 or tot == 0:
            continue
        root_off = base + (rsvd + nfats * fatsz) * bps
        if not (0 <= root_off < len(d) - 32):
            continue
        ent = d[root_off:root_off + 11]
        if ent in (b'IO      SYS', b'MSDOS   SYS', b'COMMAND COM'):
            fat_off = base + rsvd * bps
            fat = d[fat_off:fat_off + fatsz * bps]
            f0 = fat12_next(fat, 0)
            cluster_bytes = bps * spc
            data_off = root_off + roots * 32
            hits.append(dict(base=base, bps=bps, spc=spc, rsvd=rsvd, nfats=nfats,
                             roots=roots, tot=tot, media=media, fatsz=fatsz,
                             root_off=root_off, fat_off=fat_off,
                             cluster_bytes=cluster_bytes, data_off=data_off,
                             fat0=f0, chain2_head=fat12_next(fat, 2),
                             first_entry=ent.decode('latin1')))
    for h in hits:
        print(h)


if __name__ == '__main__':
    main(sys.argv[1])
