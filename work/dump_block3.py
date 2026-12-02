import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'tools')
import txb_codec as C

recs, _ = C.parse(C.BASE + r'\work\extract\V_ANGEL\CMD00   TXB')
for r in recs[52:75]:
    end = r['raw'][-3:].hex(' ')
    codes = ' '.join('%02X' % b for b in r['raw']
                     if b in (0x1a, 0x21, 0x22, 0x23, 0x24, 0x25))
    print('%3d %-6s end=%-8s codes=%-9s %s'
          % (r['id'], r['kind'], end, codes, r['text']))
