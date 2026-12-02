"""Codec for Virgin Angel's CMD00.TXB text bank (engine-verified).

Encoding, as proven by disassembly of work/M_unpacked.bin:

  file      : 4-byte magic b'CRTX', then the whole remainder XOR 0xFF
  records   : NUL (0x00) terminated, in file order
  controls  : 0x12  page/paragraph break (also stands alone as its own record)
              0x13  speaker-name marker: the rest of the record is the name
              5C 65 b'\\e'  end-of-block marker (always the last bytes of a record)
  2-byte    : raw Shift-JIS pair after XOR (rendered from the PC-98 kanji ROM
              via INT 18h AH=14h, SJIS->JIS conversion at 0x1A96:0002)
  1-byte    : index into a 90-entry character table stored at 0xB850 in the
              unpacked engine, in usage-frequency order:
                 0xA0..0xDF -> table[0..63]
                 0x41..0x5A -> table[64..89]
              (glyphs are pre-rendered 8x16 bitmaps in a runtime cache)
"""
import sys

BASE = r"C:\Users\inmul\Documents\OpenCode Proyectos\virgin-angel-es"
ENG = BASE + r"\work\M_unpacked.bin"
TABLE_OFF = 0xB850
TABLE_MAX = 90
MAGIC = b'CRTX'
XOR = 0xFF

_enc = 'cp932'


def load_table(path=ENG):
    """Return (chars, pairs) for the 90 dialogue slots."""
    eng = open(path, 'rb').read()
    chars, pairs = [], []
    for i in range(TABLE_MAX):
        pair = eng[TABLE_OFF + 2 * i: TABLE_OFF + 2 * i + 2]
        if len(pair) < 2 or pair == b'\x00\x00':
            break
        pairs.append(pair)
        chars.append(pair.decode(_enc))
    return chars, pairs


def slot_of(ch, chars):
    """Return the 1-byte code for a character, or None."""
    for i, c in enumerate(chars):
        if c == ch:
            return (0xA0 + i) if i < 64 else (0x41 + i - 64)
    return None


RESERVED = ((0x41, 0x5A), (0xA0, 0xDF))

# --- injected Spanish glyphs -------------------------------------------------
# These characters do not exist in the stock font; tools/make_accent_font.py
# paints them into the empty JIS ku 85 of a patched FREECG98.BMP. The engine
# converts the pairs below like any other 2-byte character, so they use the
# normal kanji draw path. ku 85 is unused by the script (max ku is 81).
ACCENT_KU = 85
ACCENTS = 'áéíóúñüÁÉÍÓÚÑÜ¿¡'
ACCENT_TEN = {ch: i + 1 for i, ch in enumerate(ACCENTS)}
_ACCENT_BY_BYTES = {}


def accent_bytes(ch):
    """Raw Shift-JIS pair for an injected glyph, or None."""
    ten = ACCENT_TEN.get(ch)
    if ten is None:
        return None
    # odd ku 85: lead 0xC1 + 42 = 0xEB, trail = ten_1based + 0x3F
    return bytes([0xC1 + (ACCENT_KU - 1) // 2, ten + 0x3F])


def accent_char(pair):
    """Inverse of accent_bytes: b'\\xEB\\x40' -> 'á'."""
    if not _ACCENT_BY_BYTES:
        for ch in ACCENTS:
            _ACCENT_BY_BYTES[accent_bytes(ch)] = ch
    return _ACCENT_BY_BYTES.get(pair)


def to_fullwidth(text):
    """Map ASCII 0x20..0x7E to full-width forms.

    Raw ASCII must never reach the TXB: codes 0x41-0x5A and 0xA0-0xDF are
    table slots, so a literal 'P' or a lone 0x82 lead byte would be read as a
    different character.
    """
    out = []
    for ch in text:
        o = ord(ch)
        if ch == ' ':
            out.append('\u3000')
        elif 0x21 <= o <= 0x7E:
            out.append(chr(o + 0xFEE0))
        else:
            out.append(ch)
    return ''.join(out)


def encode_text(text, chars, fullwidth_ascii=True):
    """Encode a string into TXB bytes (1-byte slots where possible, else SJIS).

    Raises ValueError for characters that neither the 90-slot table nor
    Shift-JIS can represent, or that would collide with a reserved code.
    """
    if fullwidth_ascii:
        text = to_fullwidth(text)
    out = bytearray()
    for ch in text:
        acc = accent_bytes(ch)
        if acc is not None:
            out += acc
            continue
        code = slot_of(ch, chars)
        if code is not None:
            out.append(code)
            continue
        try:
            enc = ch.encode(_enc)
        except UnicodeEncodeError:
            raise ValueError('character %r (U+%04X) has no Shift-JIS or slot code'
                             % (ch, ord(ch)))
        if len(enc) == 1:
            raise ValueError('character %r encodes to the single byte %02X, which '
                             'collides with a 1-byte code slot' % (ch, enc[0]))
        out += enc
    return bytes(out)


def decode_record(rec, chars):
    """Decode one record's bytes into (text, speaker_or_None, flags)."""
    out = []
    speaker = None
    flags = []
    i = 0
    while i < len(rec):
        b = rec[i]
        if b == 0x12:
            out.append('\n')
            flags.append('break')
            i += 1
            continue
        if b == 0x13:
            flags.append('speaker')
            i += 1
            name = []
            while i < len(rec) and rec[i] != 0x12:
                nb = rec[i]
                if 0x81 <= nb <= 0x9F or 0xE0 <= nb <= 0xEF:
                    pair = rec[i:i + 2]
                    name.append(accent_char(pair) or pair.decode(_enc, 'replace'))
                    i += 2
                elif 0xA0 <= nb <= 0xDF:
                    name.append(chars[nb - 0xA0])
                    i += 1
                elif 0x41 <= nb <= 0x5A:
                    name.append(chars[64 + nb - 0x41])
                    i += 1
                else:
                    name.append('{%02X}' % nb)
                    i += 1
            speaker = ''.join(name)
            continue
        if b == 0x5C and i + 1 < len(rec) and rec[i + 1] == 0x65:
            flags.append('end')
            i += 2
            continue
        if 0x81 <= b <= 0x9F or 0xE0 <= b <= 0xEF:
            pair = rec[i:i + 2]
            out.append(accent_char(pair) or pair.decode(_enc, 'replace'))
            i += 2
            continue
        if 0xA0 <= b <= 0xDF:
            out.append(chars[b - 0xA0])
            i += 1
            continue
        if 0x41 <= b <= 0x5A:
            out.append(chars[64 + b - 0x41])
            i += 1
            continue
        if b == 0x20:
            out.append(' ')
            i += 1
            continue
        out.append('{%02X}' % b)
        flags.append('unknown%02X' % b)
        i += 1
    return ''.join(out), speaker, flags


def parse(path, table_path=ENG):
    """Parse a TXB file into a list of record dicts."""
    chars, _ = load_table(table_path)
    raw = open(path, 'rb').read()
    if raw[:4] != MAGIC:
        raise ValueError('bad magic %r' % raw[:4])
    body = bytes(b ^ XOR for b in raw[4:])
    recs = []
    off = 0
    for chunk in body.split(b'\x00'):
        recs.append(chunk)
    trailing_nul = body.endswith(b'\x00')
    if trailing_nul:
        recs = recs[:-1]
    out = []
    for i, rec in enumerate(recs):
        text, speaker, flags = decode_record(rec, chars)
        kind = 'texto'
        if speaker is not None:
            kind = 'nombre'
        elif rec == b'\x12':
            kind = 'salto'
        elif rec == b'':
            kind = 'vacio'
        out.append(dict(id=i, offset=off, length=len(rec), raw=rec,
                        text=text, speaker=speaker, kind=kind,
                        flags=[f for f in flags if not f.startswith('unknown')],
                        unknown=[f for f in flags if f.startswith('unknown')]))
        off += len(rec) + 1
    return out, dict(trailing_nul=trailing_nul, body_len=len(body),
                     magic=raw[:4].decode('latin1'), clock=None)


def rebuild(records, trailing_nul=False):
    """Rebuild TXB bytes from record dicts (raw is authoritative).

    The shipped file has no NUL after the final record, so the terminator is
    inserted *between* records only; trailing_nul keeps the option open.
    """
    body = b'\x00'.join(r['raw'] for r in records)
    if trailing_nul:
        body += b'\x00'
    return MAGIC + bytes(b ^ XOR for b in body)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    recs, meta = parse(BASE + r"\work\extract\V_ANGEL\CMD00   TXB")
    print('records', len(recs), meta)
    print('kinds', {k: sum(1 for r in recs if r['kind'] == k)
                    for k in ('texto', 'nombre', 'salto', 'vacio')})
    chars, _ = load_table()
    same = rebuild(recs) == open(BASE + r"\work\extract\V_ANGEL\CMD00   TXB", 'rb').read()
    print('round-trip byte identical:', same)
