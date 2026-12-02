import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'tools')
import fat12
import txb_codec as C
from import_txb import BOOT, TXB_PATH

chars, _ = C.load_table()
img = r'output\test\VA_es_block3.hdi'
fs = fat12.Fat12RW(img, BOOT)
files = []
fat12.walk(fs, 0, '', files)
entry = next(f for f in files if f['path'] == TXB_PATH)
back = fs.read_chain(entry['cluster'], entry['size'])
fs.f.close()
body = bytes(b ^ 0xFF for b in back[4:])
raw = body.split(b'\x00')
print('records', len(raw), 'empty', sum(1 for r in raw if not r))
hit = None
for i, r in enumerate(raw):
    t = C.decode_record(r, chars)[0]
    if 'Ｇｒａｃｉａｓ' in t:
        hit = i
        break
print('hit', hit)
for i in range(hit - 2, hit + 10):
    r = raw[i]
    print(i, len(r), hex(len(r)), repr(C.decode_record(r, chars)[0]))
