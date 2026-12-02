"""Compare two images file by file, and check every FAT chain for problems."""
import hashlib
import sys

sys.path.insert(0, r"C:\Users\inmul\Documents\OpenCode Proyectos\virgin-angel-es\tools")
import fat12

BOOT = 0x9400
A = r"C:\Users\inmul\Downloads\Virgin-Angel_PC-98_JA_HDI-Version\v8718_Virgin_Angel.hdi"
B = r"C:\Users\inmul\Documents\OpenCode Proyectos\virgin-angel-es\output\test\VA_es_block1.hdi"

sys.stdout.reconfigure(encoding='utf-8')


def load(path):
    fs = fat12.Fat12(path, BOOT)
    files = []
    fat12.walk(fs, 0, '', files)
    out = {}
    for f in files:
        if f['dir']:
            continue
        out[f['path']] = (f['size'], hashlib.sha256(
            fs.read_chain(f['cluster'], f['size']) if f['size'] else b'').hexdigest())
    return fs, out


fa, a = load(A)
fb, b = load(B)
print('files', len(a), len(b))
print('chain problems A', fa.problems)
print('chain problems B', fb.problems)
print('free clusters A', len(fa.free_clusters()) if hasattr(fa, 'free_clusters') else 'n/a')
diff = [p for p in a if p not in b or a[p] != b[p]]
print('differing files:', diff)
for p in diff:
    print('  ', p, a[p][0], '->', b[p][0])
same_cluster = sum(1 for p in a if p in b and a[p] == b[p])
print('identical files:', same_cluster)
