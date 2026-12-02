"""Decode CMD00.TXB using the engine's own 1-byte character table.

Table located in work/M_unpacked.bin at 0xB850: 90 u16 Shift-JIS values,
ordered by usage frequency (code 0xA0..0xDF -> index 0..63,
code 0x41..0x5A -> index 64..89).

Usage:  python tools/decode_txb.py [first] [last]
"""
import sys

BASE = r"C:\Users\inmul\Documents\OpenCode Proyectos\virgin-angel-es"
ENG = BASE + r"\work\M_unpacked.bin"
TXB = BASE + r"\work\extract\V_ANGEL\CMD00   TXB"
TABLE_OFF = 0xB850
TABLE_MAX = 90

sys.stdout.reconfigure(encoding='utf-8')

eng = open(ENG, 'rb').read()
txb = open(TXB, 'rb').read()

table = []
for i in range(TABLE_MAX):
    pair = eng[TABLE_OFF + 2 * i: TABLE_OFF + 2 * i + 2]
    if pair == b'\x00\x00':
        break
    try:
        ch = pair.decode('cp932')
    except UnicodeDecodeError:
        ch = '?%04X' % (pair[0] << 8 | pair[1])
    table.append(ch)

print('table entries:', len(table))
for row in range(0, len(table), 10):
    print('  %2d: %s' % (row, ' '.join('%s(%02X)' % (c, 0xA0 + i)
                                       for i, c in enumerate(table[row:row + 10], row))))
print('flat:', ''.join(table))


def code_to_char(b, ascii_literal):
    if 0xA0 <= b <= 0xDF:
        i = b - 0xA0
        return table[i] if i < len(table) else '{?%02X}' % b
    if 0x41 <= b <= 0x5A:
        if ascii_literal:
            return chr(b)
        i = 64 + (b - 0x41)
        return table[i] if i < len(table) else '{?%02X}' % b
    return None


def decode_record(rec, ascii_literal):
    out = []
    i = 0
    while i < len(rec):
        b = rec[i]
        if 0x81 <= b <= 0x9F or 0xE0 <= b <= 0xEF:
            pair = rec[i:i + 2]
            try:
                out.append(pair.decode('cp932'))
            except UnicodeDecodeError:
                out.append('{%02X%02X}' % (b, rec[i + 1]))
            i += 2
            continue
        c = code_to_char(b, ascii_literal)
        if c is not None:
            out.append(c)
        elif b == 0x12:
            out.append('<BR>')
        elif b == 0x13:
            out.append('<SPK>')
        elif b == 0x1B:
            out.append('<ESC>')
        elif b == 0x5C and i + 1 < len(rec) and rec[i + 1] == 0x65:
            out.append('<END>')
            i += 2
            continue
        elif 0x20 <= b < 0x7F:
            out.append(chr(b))
        else:
            out.append('{%02X}' % b)
        i += 1
    return ''.join(out)


data = bytes(b ^ 0xFF for b in txb)[4:]
recs = data.split(b'\x00')

first = int(sys.argv[1]) if len(sys.argv) > 1 else 0
last = int(sys.argv[2]) if len(sys.argv) > 2 else 40

for ascii_literal in (True, False):
    print('\n===== ASCII 0x41-0x5A as %s =====' % ('literal letters' if ascii_literal else 'table indices'))
    for idx in range(first, min(last, len(recs))):
        print('[%4d] %s' % (idx, decode_record(recs[idx], ascii_literal)))
