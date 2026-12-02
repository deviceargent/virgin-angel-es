"""Read-only extraction of the Virgin Angel HDI with a full evidence manifest.

Usage: python tools/extract_hdi.py <image.hdi> <outdir> [boot_offset]
Writes only below <outdir>; the source image is opened 'rb' and never modified.
"""
import hashlib
import json
import os
import struct
import sys

from fat12 import Fat12


def dec_name(raw):
    b = bytearray(raw)
    if b and b[0] == 0x05:
        b[0] = 0xE5
    return bytes(b).decode('cp932', 'backslashreplace').rstrip()


def sanitize(name):
    name = name.replace('/', '_').replace('\\', '_')
    return name if name not in ('', '.', '..') else '_'


def list_tree(fs):
    out = []

    def walk(clus, path):
        for e in fs.listdir(clus):
            nm = dec_name(e['raw'][:11])
            if nm in ('.', '..') or e['raw'][0] == 0x2E:
                continue
            nm = sanitize(nm)
            p = path + '/' + nm
            rec = dict(path=p, attr=e['attr'], size=e['size'],
                       cluster=e['cluster'], raw_name=e['raw'][:11].hex())
            if e['attr'] & 0x10:
                rec['dir'] = True
                out.append(rec)
                walk(e['cluster'], p)
            else:
                rec['dir'] = False
                out.append(rec)

    walk(0, '')
    return out


def main(img, outdir, boot):
    fs = Fat12(img, boot)
    os.makedirs(outdir, exist_ok=True)
    tree = list_tree(fs)
    manifest = []
    for rec in tree:
        if rec['dir']:
            os.makedirs(os.path.join(outdir, rec['path'].lstrip('/')), exist_ok=True)
            manifest.append(rec)
            continue
        data = fs.read_chain(rec['cluster'], rec['size'])
        dest = os.path.join(outdir, rec['path'].lstrip('/'))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, 'wb') as fh:
            fh.write(data)
        rec['sha256'] = hashlib.sha256(data).hexdigest()
        rec['extracted_size'] = len(data)
        manifest.append(rec)
    meta = dict(source=os.path.abspath(img),
                source_sha256=hashlib.sha256(open(img, 'rb').read()).hexdigest(),
                boot_offset=hex(boot), bps=fs.bps, spc=fs.spc, rsvd=fs.rsvd,
                nfats=fs.nfats, roots=fs.roots, tot=fs.tot, fatsz=fs.fatsz,
                media=fs.media, cluster_bytes=fs.cluster_bytes,
                fat_off=hex(fs.fat_off), root_off=hex(fs.root_off),
                data_off=hex(fs.data_off), nclusters=fs.nclusters,
                problems=fs.problems, entries=manifest)
    with open(os.path.join(outdir, 'MANIFEST.json'), 'w', encoding='utf-8') as fh:
        json.dump(meta, fh, indent=1, ensure_ascii=False)
    print('files %d dirs %d problems %s' % (
        sum(1 for r in manifest if not r['dir']),
        sum(1 for r in manifest if r['dir']), fs.problems))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3], 0) if len(sys.argv) > 3 else 0x9400)
