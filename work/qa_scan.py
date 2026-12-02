import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'tools')
import txb_codec as C

recs, _ = C.parse(C.BASE + r'\work\extract\V_ANGEL\CMD00   TXB')
by = {r['id']: r for r in recs}
es = json.load(open('work/es_blocks_all.json', encoding='utf-8'))
bad = '\\|~`'
flags = []
for k, t in es.items():
    rid = int(k)
    r = by[rid]
    hits = sorted({ch for ch in t if ch in bad})
    if hits:
        flags.append(('ascii-symbol %s' % hits, rid, t[:70]))
    if '  ' in t:
        flags.append(('double-space', rid, t[:60]))
    if t != t.strip():
        flags.append(('untrimmed', rid, t[:60]))
print('flags', len(flags))
for f in flags[:50]:
    print(f[0], f[1], repr(f[2]))
