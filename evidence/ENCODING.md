# CMD00.TXB — text bank encoding (evidence)

Status: **confirmed by disassembly + byte-exact round-trip**, except where marked
*inferred* or *unknown*. Engine image used for every address below:
`work/M_unpacked.bin` (unpacked `M.EXE`, EXEPACK stub executed under Unicorn;
addresses are file offsets in that dump, i.e. `linear - 0x10000`).

## 1. Container

| property | value | how it was confirmed |
|---|---|---|
| path in image | `/V_ANGEL/CMD00   TXB` (8.3, trailing spaces) | FAT12 root walk, 89 files |
| size | 106,376 bytes | directory entry |
| SHA-256 | `64ADA224078B0CBCDFBC36005657C6D9453553D4ED28D6681626F59652668D99` | extracted copy |
| magic | `43 52 54 58` = `CRTX` | first 4 bytes, **not** obfuscated |
| obfuscation | every byte after the magic is **XOR 0xFF** | `午前` = CP932 `8c df 91 4f`; on disk `73 20 6e b0` |
| record model | NUL (`0x00`) separated, no terminator after the last record | parse+rebuild is byte identical |

The XOR was verified against 5,520 records and a full rebuild:

```
records 5520  body_len 106372  magic CRTX
kinds {'texto': 3470, 'nombre': 375, 'salto': 1565, 'vacio': 110}
round-trip byte identical: True      # tools/txb_codec.py
```

## 2. Character model

Two rendering paths exist in the engine; the first byte decides which one runs.

### 2-byte characters — Shift-JIS, drawn from the PC-98 kanji ROM

* lead byte `0x81–0x9F` / `0xE0–0xEF`, trail byte follows
* `0x2D3F` classifies the byte through the table at `0x1155`, bit 2 = 2-byte char
* `lcall 0x1A96:0002` (dump `0x0A962`) converts Shift-JIS → JIS
  (lead `<0xA0` ? `-0x81` : `-0xC1`, row = `lead*2+0x21`, column = trail `-0x7E` / `-0x1F` / `-0x20`)
* `INT 18h AH=14h` fetches the 16×16 glyph from the kanji ROM

Consequence: every JIS X 0208 character the ROM contains can be written in the
script, including full-width Latin (`Ａ-Ｚ ａ-ｚ ０-９`) and full-width punctuation.

### Spanish accent codes (`EB40`–`EB4F`)

JIS X 0208 has no accented Latin or `¿ ¡`, so 16 glyphs are added to a patched
`FREECG98.BMP` in JIS ku 85 (empty in the stock file, unused by the script):

| pair | char | pair | char | pair | char | pair | char |
|---|---|---|---|---|---|---|---|
| `EB40` | á | `EB44` | ú | `EB48` | É | `EB4C` | Ñ |
| `EB41` | é | `EB45` | ñ | `EB49` | Í | `EB4D` | Ü |
| `EB42` | í | `EB46` | ü | `EB4A` | Ó | `EB4E` | ¿ |
| `EB43` | ó | `EB47` | Á | `EB4B` | Ú | `EB4F` | ¡ |

`txb_codec.accent_bytes()` / `accent_char()` handle the mapping; the codes go
through the normal 2-byte path, so nothing else changes. Details, cell math and
the emulator-only limitation: `evidence/ACCENT-FONT.md`.

### 1-byte characters — 90 slots, frequency-ordered table

* the engine keeps a 256-entry far-pointer table of 8×16 glyphs at
  `[0x15fa]:0x7C0` (`0x5B92` copies 16 bytes per code)
* the *meaning* of each code comes from a 90-entry table of Shift-JIS values at
  **`0xB850`** in the unpacked engine
* slot order is **usage frequency**, not JIS order — that is why the byte counts
  fall monotonically with the code value across both ranges

| slot range | maps to |
|---|---|
| `0xA0–0xDF` | table index `0..63` |
| `0x41–0x5A` | table index `64..89` |

The table (index → character), exactly as stored:

| slots | | | | | | | | | |
|---|---|---|---|---|---|---|---|---|---|
| A0=、 | A1=… | A2=の | A3=い | A4=に | A5=　 | A6=て | A7=。 | A8=た | A9=ク |
| AA=っ | AB=を | AC=る | AD=な | AE=し | AF=が | B0=は | B1=と | B2=！ | B3=か |
| B4=で | B5=ん | B6=ら | B7=キ | B8=ラ | B9=れ | BA=う | BB=あ | BC=ユ | BD=ム |
| BE=「 | BF=」 | C0=モ | C1=だ | C2=く | C3=す | C4=り | C5=ま | C6=ン | C7=さ |
| C8=も | C9=ー | CA=そ | CB=よ | CC=こ | CD=ボ | CE=き | CF=ッ | D0=イ | D1=け |
| D2=ス | D3=？ | D4=え | D5=ち | D6=～ | D7=サ | D8=め | D9=わ | DA=コ | DB=人 |
| DC=レ | DD=ナ | DE=お | DF=シ | 41=ゃ | 42=事 | 43=ト | 44=み | 45=せ | 46=ル |
| 47=タ | 48=女 | 49=や | 4A=ね | 4B=・ | 4C=『 | 4D=』 | 4E=チ | 4F=メ | 50=じ |
| 51=リ | 52=つ | 53=ド | 54=ブ | 55=ぁ | 56=一 | 57=見 | 58=言 | 59=出 | 5A=ど |

Note the kanji that made the top 90: `人 事 女 一 見 言 出`. Their 8×16 glyphs are
built at runtime from the kanji ROM, so the slot table is really a "which ROM
character to draw" list, not a font of its own.

## 3. Control bytes

| bytes | meaning | evidence |
|---|---|---|
| `00` | record separator | 5,520 records, rebuild byte identical |
| `12` | page/paragraph break; often a whole record by itself (1,565×) | decoded text lines |
| `13` | speaker marker: rest of the record is the name (375×) | exposes `ムラクモ`, `ケンゾウ`, `ユキ`, `ササメ` |
| `5C 65` | `\e` end-of-block, always last in its record (375×) | equals the `0x13` count |
| `1A` | record prefix, 213×, **semantics unknown** (looks like a display flag: narration vs. speech box) | always byte 0 |
| `21 22` | single record (`id=29`), **unknown**; renders as UI glyphs `!`/`"` from the static T1 font | `0x21`=stroke+dot, `0x22`=two slants |
| `23 24…24 25` | 20 records, a horizontal-rule / leader effect built from three 8×16 pieces (`0x23`=`#######`, `0x24`=`########`, `0x25`=`#######.` at the same row) | T1 glyph dump |

Translation rule: `23 24* 25` may be replaced by `…` (slot `0xA1`), which is what
the script itself uses for ellipses most of the time. `1A`/`21`/`22` must be
preserved verbatim or dropped deliberately.

## 4. Addressing — fixed offsets or record index?

**Inferred (strong): records are addressed by index, not by byte offset.**

* `0x58E0` is the "give me text record N" routine: it compares `N` against the
  count at `[0x17C2]` and bails out on `N < 0` or `N >= count`.
* `[0x17C2]` is written at `0x5B7F` (`mov [0x17c2], cx`) by a loop that walks an
  array in 8-byte steps (`add bx, 8 / inc cx`).
* entry base is `+0x72C`, and `0x5992`/`0x59B8` read a **far pointer**
  (`es:[bx+0x72c]`, `es:[bx+0x72e]`) from each entry.

So the loader turns the TXB into one pointer (plus 4 more bytes) per record.
If that holds, individual records may **change length** and the file may change
size, as long as the record count and order stay the same.
**Not yet verified in a running game** — see `STATUS.md`, gate G4.

## 5. Size pressure (why this matters)

Spanish needs accented Latin and `¿ ¡`; **JIS X 0208/CP932 contains none of
them** (checked programmatically over all valid CP932 pairs). Full-width Latin
costs 2 bytes per character, while kana cost 1 byte, so a faithful Spanish
script is roughly 2–3× the byte length of the Japanese. Example, record 0:

```
JA      午前０時５０分　ボクは新木場のインターで首都高速をおりて   42 bytes / 28 chars
ES      Son las 0:50. Bajo por el acceso de Shinkiba a la autopista.  63 chars = 126 bytes
```

That confirms record lengths must be allowed to grow for a real translation.
Accents are solved at the font level (patched `FREECG98.BMP`, engine untouched,
see `evidence/ACCENT-FONT.md`), so accented letters cost 2 bytes like any kanji.

## 6. Reproduction

```
python tools/txb_codec.py         # counts + byte-exact round-trip assertion
python tools/make_accent_font.py  # output/font/FREECG98_ES.BMP + preview
python tools/inject_font_test.py  # accent test image + report
python tools/export_txb.py     # output/CMD00_TXB.xlsx, output/script_ja.txt, work/txb_map.json
python tools/inject_test.py    # reversible single-line experiment on an image copy
```
