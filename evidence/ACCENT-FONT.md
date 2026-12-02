# Spanish accent glyphs for Virgin Angel (PC-98)

Status: **confirmed in-game** 2026-11-16. This note records how the accent
glyphs are produced, where they live, and what the approach can and cannot do.

## Why a font at all

The game draws every 2-byte character from the PC-98 kanji glyph RAM through
`INT 18h AH=14h` (see `evidence/ENCODING.md`). JIS X 0208 has no `á é í ó ú ñ
ü Á É Í Ó Ú Ñ Ü ¿ ¡`, so a translated line cannot show them unless the glyph
source itself contains them.

Rewriting the engine to draw text differently is out of scope, and the original
`M.EXE` must stay intact. So the glyphs are added to the **font**, in code
points the script never uses.

## Glyph source chain (confirmed)

DOSBox-X builds its PC-98 font RAM at startup from (in priority order)
`FONT.ROM` → `pc-98 fontx sbcs/dbcs` → `pc-98 anex86 font` →
`ANEX86.BMP`/`FREECG98.BMP`. Its own log confirms which step ran:

```
$ dosbox-x -conf work\run\va_font.conf   (log file work\run\dosbox_font.log)
PC-98 font loading: FONT.ROM not found
ANEX86.BMP/FREECG98.BMP font loaded
```

With `pc-98 anex86 font = <patched BMP>` the loader reads the patched file
instead of the bundled one. Source references:

* `src/ints/int10.cpp` — `Load_FONT_ROM`, `Load_FontX2_As_PC98`,
  `Load_Anex86_Font` (loader order and BMP decoding)
* `src/ints/bios.cpp` — `INT18_PC98_Handler`, `case 0x14` (glyph index)
* engine `lcall 0x1A96:0x0002` in `work/M_unpacked.bin` (SJIS→JIS)

The index arithmetic is:

```
INT 18h AH=14h, DX = JIS word (dh = row byte, dl = cell byte)
font RAM offset = ((dl & 0x7F) * 128 + ((dh - 0x20) & 0x7F)) * 16 * 2

BMP cell (top-down, 1 bit per pixel, ink = black)
    x = ku * 16          (ku = dh - 0x20)
    y = (ten + 0x20) * 16  (ten = dl - 0x20, 1-based)
```

**The BMP grid is transposed**: rows are the JIS cell byte (ten), columns are
the JIS row (ku). Six independent glyphs were checked cell-by-cell against the
displayed text (午, 前, 新, 木, 国, 時) before relying on this.

## Where the glyphs go

| ku 85, ten | char | Shift-JIS | font RAM index |
|---|---|---|---|
| 1 | á | `EB 40` | `(33*128 + 85) * 32` |
| 2 | é | `EB 41` | |
| 3 | í | `EB 42` | |
| 4 | ó | `EB 43` | |
| 5 | ú | `EB 44` | |
| 6 | ñ | `EB 45` | |
| 7 | ü | `EB 46` | |
| 8 | Á | `EB 47` | |
| 9 | É | `EB 48` | |
| 10 | Í | `EB 49` | |
| 11 | Ó | `EB 4A` | |
| 12 | Ú | `EB 4B` | |
| 13 | Ñ | `EB 4C` | |
| 14 | Ü | `EB 4D` | |
| 15 | ¿ | `EB 4E` | |
| 16 | ¡ | `EB 4F` | |

Why these are safe:

* JIS ku 85–88 and 93–94 are empty in `FREECG98.BMP` (7,824 non-empty cells;
  occupancy checked cell by cell).
* The game's script uses no character above ku 81 (maximum ku observed: 81).
* The engine's SJIS→JIS routine maps lead `0xEB` to `dh = 0x75` (ku 85) with no
  special case, so the pairs take the normal kanji path.
* The stock glyphs at ku 1 and ku 3 (full-width Latin and punctuation) are the
  shape sources, so the accents match the game's 1-px stroke weight instead of
  a modern TrueType rasterisation. Capitals are shifted down two rows to make
  room; `¿` and `¡` are 180-degree rotations of the stock `？` and `！`.

## Files

| file | bytes | SHA-256 |
|---|---|---|
| `output/font/FREECG98_ES.BMP` | 524,350 | `A234034E936D2689767E1407561F274C1C5F366A095D6D92D84A2E73FC2B7032` |
| `output/test/VA_font_es.hdi` | 10,479,616 | `84EF2A228F174410CBCA8F2346879688543C4FDB422D9317CB7128CF4FE08BF1` |

The BMP keeps its original header byte for byte; only 335 bytes inside the
16 target cells change (`output/font/accent_font_report.json`).

The test image rewrites record 0 to
`áéíóú ñü ÁÉÍÓÚ ÑÜ ¿¡ 2080` (45 bytes) and patches the file size
(106,376 → 106,379) at image offset `0x10B880 + 28`. Record 1 and every other
file are untouched; no changed byte falls outside the TXB clusters plus those
four size bytes (`output/test/inject_font_report.json`).

## Reproduction

```
python tools\make_accent_font.py          # BMP + preview strip + report
python tools\inject_font_test.py          # test image + report
runtime\dosbox-x\bin\x64\Release\dosbox-x.exe -conf work\run\va_font.conf
```

`work\run\va_font.conf` adds only:

```
[pc98]
pc-98 anex86 font = ...\output\font\FREECG98_ES.BMP
```

On screen: `evidence/shot_accent_font.png` shows the line with all 16 glyphs
and the untouched Japanese line below it. The preview strip
(`output/font/accent_preview.png`) shows the glyph cells alone.

## Limits, stated plainly

* **This is an emulator-side asset.** A real PC-98 keeps its kanji glyphs in
  mask ROM; the game cannot change them. Running the patch on hardware would
  need the engine to draw its own glyphs, which is outside the agreed scope.
  The supported runtime is DOSBox-X (PC-98 machine mode) with this BMP.
* The BMP must be supplied with the build and selected through
  `pc-98 anex86 font`; if the emulator falls back to stock `FREECG98.BMP`, the
  accent cells are blank and accented letters disappear (they do **not** turn
  into wrong kanji, because those cells are empty in the stock file).
* Other PC-98 emulators use different font containers (Anex86 uses
  `ANEX86.BMP`, Neko Project uses `.fnt`); the glyph data here can be converted,
  but that is a separate task and has not been done.
* Only the 16 characters above exist. `ª º ç Ç` and any other Latin-1 mark used
  by a future translation would need new cells (ku 85 ten 17+ are still free).
