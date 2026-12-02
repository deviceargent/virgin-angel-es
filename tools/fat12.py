"""Read-only FAT12 reader for the Virgin Angel HDI (evidence-driven).

Layout was derived from the on-disk BPB at 0x9400:
  bytes/sector 1024, sectors/cluster 4, reserved 1, 2 FATs x 4 sectors,
  768 root entries, total 9900 sectors, media 0xF8, FAT12.

The reader never writes.  It records every validation failure instead of
guessing, and refuses chains that loop or run past the data area.
"""
import json
import struct
import sys
import os


class Fat12:
    def __init__(self, path, boot_off):
        self.path = path
        self.f = open(path, 'rb')
        self.boot = boot_off
        self.f.seek(boot_off)
        bs = self.f.read(1024)
        self.bps = struct.unpack_from('<H', bs, 11)[0]
        self.spc = bs[13]
        self.rsvd = struct.unpack_from('<H', bs, 14)[0]
        self.nfats = bs[16]
        self.roots = struct.unpack_from('<H', bs, 17)[0]
        self.tot = struct.unpack_from('<H', bs, 19)[0] or struct.unpack_from('<I', bs, 32)[0]
        self.media = bs[21]
        self.fatsz = struct.unpack_from('<H', bs, 22)[0]
        self.cluster_bytes = self.bps * self.spc
        self.fat_off = boot_off + self.rsvd * self.bps
        self.root_off = boot_off + (self.rsvd + self.nfats * self.fatsz) * self.bps
        self.data_off = self.root_off + self.roots * 32
        self.nclusters = (self.tot - (self.rsvd + self.nfats * self.fatsz) -
                          (self.roots * 32) // self.bps) // self.spc + 2
        self.fat = self.f.read()  # small: read whole FAT copy
        self.f.seek(self.fat_off)
        self.fat = self.f.read(self.fatsz * self.bps)
        self.problems = []

    def next_cluster(self, c):
        off = c + c // 2
        if off + 1 >= len(self.fat):
            return None
        v = self.fat[off] | (self.fat[off + 1] << 8)
        return (v >> 4) if (c & 1) else (v & 0xFFF)

    def chain(self, first):
        out, seen = [], set()
        c = first
        while 2 <= c < 0xFF8:
            if c in seen:
                self.problems.append('loop at cluster %d' % c)
                return out
            if c >= self.nclusters:
                self.problems.append('cluster %d beyond %d' % (c, self.nclusters))
                return out
            seen.add(c)
            out.append(c)
            c = self.next_cluster(c)
            if c is None:
                self.problems.append('chain read past FAT')
                return out
        if c != 0xFFF:
            self.problems.append('bad chain end %r for start %d' % (c, first))
        return out

    def read_chain(self, first, size):
        data = bytearray()
        for c in self.chain(first):
            self.f.seek(self.data_off + (c - 2) * self.cluster_bytes)
            data += self.f.read(self.cluster_bytes)
            if len(data) >= size:
                break
        if len(data) < size:
            self.problems.append('short read: want %d got %d' % (size, len(data)))
        return bytes(data[:size])

    def entries(self, raw):
        out = []
        for i in range(0, len(raw), 32):
            e = raw[i:i + 32]
            if len(e) < 32 or e[0] == 0x00:
                break
            if e[0] == 0xE5:
                continue
            name = e[:11].decode('latin1').rstrip()
            attr = e[11]
            clus = e[26] | (e[27] << 8)
            size = struct.unpack_from('<I', e, 28)[0]
            out.append(dict(name=name, attr=attr, cluster=clus, size=size,
                            raw=bytes(e)))
        return out

    def root_raw(self):
        self.f.seek(self.root_off)
        return self.f.read(self.roots * 32)

    def listdir(self, clus, size=0):
        if clus == 0:
            return self.entries(self.root_raw())
        raw = self.read_chain(clus, size) if size else b''.join(
            self._cluster(c) for c in self.chain(clus))
        return self.entries(raw)

    def _cluster(self, c):
        self.f.seek(self.data_off + (c - 2) * self.cluster_bytes)
        return self.f.read(self.cluster_bytes)


class Fat12RW(Fat12):
    """Minimal write support: allocate free clusters and extend one file."""

    def __init__(self, path, boot_off):
        super().__init__(path, boot_off)
        self.f.close()
        self.f = open(path, 'r+b')

    def _fat_entry(self, c):
        off = c + c // 2
        v = self.fat[off] | (self.fat[off + 1] << 8)
        return (v >> 4) if (c & 1) else (v & 0xFFF)

    def set_fat_entry(self, c, value):
        """Write a 12-bit FAT entry into every FAT copy, keeping the neighbour."""
        value &= 0xFFF
        off = c + c // 2
        for copy in range(self.nfats):
            base = self.fat_off + copy * self.fatsz * self.bps
            self.f.seek(base + off)
            b = self.f.read(2)
            v = b[0] | (b[1] << 8)
            if c & 1:
                v = (v & 0x000F) | (value << 4)
            else:
                v = (v & 0xF000) | value
            self.f.seek(base + off)
            self.f.write(bytes([v & 0xFF, (v >> 8) & 0xFF]))
            self.f.flush()
        # keep the cached copy coherent
        self.f.seek(self.fat_off)
        self.fat = self.f.read(self.fatsz * self.bps)

    def free_clusters(self):
        return [c for c in range(2, self.nclusters) if self._fat_entry(c) == 0]

    def extend(self, last_cluster, need, writer=None):
        """Append `need` free clusters to the chain ending at last_cluster."""
        if need <= 0:
            return []
        free = self.free_clusters()
        if len(free) < need:
            raise SystemExit('not enough free clusters: need %d, have %d'
                             % (need, len(free)))
        new = free[:need]
        self.set_fat_entry(last_cluster, new[0])
        for a, b in zip(new, new[1:]):
            self.set_fat_entry(a, b)
        self.set_fat_entry(new[-1], 0xFFF)
        if writer is not None:
            for c in new:
                self.f.seek(self.data_off + (c - 2) * self.cluster_bytes)
                self.f.write(writer(c))
        return new


def walk(fs, clus, path, out):
    for e in fs.listdir(clus):
        name = e['name']
        if name in ('.', '..'):
            continue
        p = path + '/' + name
        if e['attr'] & 0x10:
            out.append(dict(path=p, dir=True, attr=e['attr'], size=0))
            walk(fs, e['cluster'], p, out)
        else:
            out.append(dict(path=p, dir=False, attr=e['attr'], size=e['size'],
                            cluster=e['cluster']))


def main(path, boot_off, outdir):
    fs = Fat12(path, boot_off)
    print(json.dumps(dict(bps=fs.bps, spc=fs.spc, rsvd=fs.rsvd, nfats=fs.nfats,
                          roots=fs.roots, tot=fs.tot, fatsz=fs.fatsz,
                          cluster_bytes=fs.cluster_bytes,
                          fat_off=hex(fs.fat_off), root_off=hex(fs.root_off),
                          data_off=hex(fs.data_off), nclusters=fs.nclusters),
                     indent=1))
    files = []
    walk(fs, 0, '', files)
    for f in files:
        print(('DIR  ' if f['dir'] else 'FILE ') + f['path'] + ('  %d' % f['size']))
    print('problems', fs.problems[:20])


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2], 0), sys.argv[3] if len(sys.argv) > 3 else None)
