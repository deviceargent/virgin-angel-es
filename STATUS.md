# Virgin Angel (PC-98, 1995) — Spanish localization — private status

Project directory: `C:\Users\inmul\Documents\OpenCode Proyectos\virgin-angel-es`
Handbook: `C:\Users\inmul\Documents\OpenCode Proyectos\pc98-ai-localization-handbook`
(fork `deviceargent/pc98-ai-localization-handbook`, `upstream` = BillyJr0127)

## Three core deliverables

| # | Deliverable | Status | Real entry point / evidence | Blocker & next step |
|---|---|---|---|---|
| 1 | Run the original game | **done** | `runtime\dosbox-x\bin\x64\Release\dosbox-x.exe -conf work\run\va.conf` boots the original to the title screen and into the first scene; `evidence\shot_original_first_scene.png` | — |
| 2 | Text exporter | **done** | `tools\export_txb.py` → `output\CMD00_TXB.xlsx` (5,520 rows), `output\script_ja.txt`, `work\txb_map.json`; `tools\txb_codec.py` asserts byte-exact rebuild. Workbook carries per-row budget (34 cells/line, reduced after `nombre`), 4-line page, `0xBF` speech close and accent font | — |
| 3 | Text importer + full ES corpus | **built, pending visual QA** | `tools\import_txb.py` wraps to 34 cells (first line after `nombre` uses `34-(nombre_es+1)`), models 4-line pages, inserts records, grows FAT, closes speech with `0xBF` (`--closer bf`), verifies by read-back, accepts `--json`/`--xlsx`. `tools\merge_blocks.py` merges per-batch `es_block*.json` into `work\es_blocks_all.json` (single source). **Corpus**: 5520 records, 3845 translatable, **3845 translated (100%)**, remaining 0, 23 batch files, CP932 preflight OK. **Full build (2026-12-01)**: `output\test\VA_es_full.hdi` (sha256 `BBFF1DF827D6D0F06DF36F918146F942C0BBC0FE11EC5B4EFF01389B6BEB49CB`, TXB 106376→337983, 5520→9242 records, 1676→2494 pages, read-back identical, 0 bytes outside TXB+size, no other files changed) + `VA_es_full_prologo.hdi` (sha256 `6C2D4C4D3F89905938E7841720F1596F7D0AA8BA7D9FA23F40CF6F6AF00E4959`, M.EXE 788 bytes changed, 0 outside M.EXE clusters). `build_full.py`, `audit_all.py`, `preflight_chars.py` all exit 0. | **Visual QA pending**: boot `work\run\va_full.conf` in DOSBox-X and spot-check prologue, scene changes, name lines, page breaks, long lines, endings. `CMD00.SCB` record refs not mapped (not needed so far; sequential). |
| 4 | Extra: `M.EXE` prologue | **done (visual check passed)** | `tools\inject_prologue.py` patches the two verbatim SJIS blocks (dump `0xAC19`, 16 lines; `0xBD51`, 6 lines) in place, padding each line to its original byte length; `work\M_es.exe` re-unpacks with the original EXEPACK stub and the unpacked diff is confined to those blocks; `output\test\VA_prologo_es.hdi` renders the prologue in Spanish with accents | B0/B1 of block 2 are not shown in the standard prologue path (translated anyway); B5 `Y así nació.` does appear at the end |

## Goal and source

Target: **Spanish**, runtime **native PC-98** (DOSBox-X PC-98 mode). Deliberate
deviation from the handbook default: the handbook's G0 assumes a port to IBM
DOS; the user's direction is to stay on PC-98 and not port. No engine logic is
rewritten and the original executable is preserved.

Source: user-supplied image
`C:\Users\inmul\Downloads\Virgin-Angel_PC-98_JA_HDI-Version\v8718_Virgin_Angel.hdi`
(10,479,616 bytes, SHA-256 `3FA3320DE1A6E73E37FD3BD3E4F12403602BA9ADFDD7D9EED7C310ED3C97ECE2`),
plus `_alts` HDM disks A/B/Master. The source is opened read-only; every write
goes to `virgin-angel-es\`.

Original untouched: yes — the source hash is re-checked by every injector. The
emulator run itself also left `work\run\va_original.hdi` byte-identical to the
source, so a play session does not dirty the image.

## User operation and delivery conventions

* Emulator: **DOSBox-X 2026.10.01** (Visual Studio SDL1 64-bit portable build,
  `dosbox-x-vsbuild-win64-2026.10.01-portable.zip`), unzipped into
  `runtime\dosbox-x\`. No PC-98 ROM files are required or used: DOSBox-X's
  built-in PC-98 BIOS boots the image and its bundled `FREECG98.BMP` supplies
  the kanji font.
* Machine settings: `work\run\va.conf` — `machine=pc98`, `memsize=16`,
  `output=surface`, `cycles=max`, 86-board FM (`pc-98 fm board = auto`).
* Boot sequence (reproducible, scripted in `tools\boot_to_scene.ps1`):
  BIOS fixed-disk menu → `1:MS-DOS 6.20` → game sound check → `2`
  (86 board with PCM) → `マウスを使用しますか` → `Y` → title menu → Enter →
  prologue (text stored in `M.EXE`) → logo → first scene (TXB records 0/1).
* Screenshots: `tools\shot.ps1` uses `PrintWindow` so it captures the emulator
  window even while occluded. Keys: `tools\key.ps1` (focus + `SendKeys`).
* Save location: none used yet; the game wrote nothing back (image unchanged
  after a full run).
* No timing or audio claim is made anywhere; the emulator's window title showed
  `100%` but no monotonic-clock comparison has been made.

## Current evidence

| Finding / problem | Confirmed, inferred, unknown | Evidence | Next experiment that can settle it |
|---|---|---|---|
| HDI header at `0x1000`, FAT12 BPB at `0x9400`, 89 files extracted, no chain problems | confirmed | `work/extract/MANIFEST.json` (`problems []`) | — |
| `M.EXE` is Microsoft EXEPACK; unpacked with its own stub under Unicorn | confirmed | `work/M_unpacked.bin`, `tools/unpack_stub.py` | — |
| `CMD00.TXB` = `CRTX` + XOR 0xFF + NUL-separated records; 5,520 records | confirmed | byte-exact round-trip, `evidence/ENCODING.md` | — |
| 1-byte dialogue codes are slots into a 90-entry frequency table at `0xB850` | confirmed | fluent Japanese decode; table in `evidence/ENCODING.md` | — |
| 2-byte text is Shift-JIS drawn from the PC-98 kanji ROM (`INT 18h AH=14h`) | confirmed | `0x2D3F` classifier, `lcall 0x1A96:2`, draw at `0x5D03` | — |
| The game boots and plays in DOSBox-X PC-98 | confirmed | `evidence/shot_original_first_scene.png` | — |
| A fixed-length Spanish line renders in-game | confirmed | `evidence/shot_patched_fixedlen.png` | — |
| A **longer** record renders and later records keep their text | confirmed | `evidence/shot_patched_varlen.png`; `output/test/inject_var_report.json` | — |
| Records are addressed by index, not byte offset | confirmed by the variable-length run | longer record 0 displayed; record 1 unchanged at its new offset | — |
| Display width is **34 full-width cells** per line (16 px pitch); the engine does **not** wrap and draws past the frame | confirmed | ruler record, `VA_wrap.hdi` / `output/captures/wrap_adv_5.png`; `evidence/PAGE-MODEL.md` | — |
| A page holds **4 line advances**; a `0x12` record (`salto`) flushes the page | confirmed | `VA_pages.hdi`; `es1v2_page2..4.png` in `evidence/PAGE-MODEL.md` | — |
| Records are read sequentially, so extra records can be inserted without touching `CMD00.SCB` | confirmed | `VA_insert.hdi` (insert before index 1) and `VA_insert2.hdi` (insert before index 3), order preserved over 5 pages | — |
| `nombre` (`0x13`) draws `NAME「` and does not advance the line | confirmed | original page 2; `evidence/PAGE-MODEL.md` | — |
| Name/first-line merge is not purely length driven: with a 16-byte name, 12 cells merged and 7/13 broke | unknown (measured) | `VA_probe_name.hdi`, `VA_probe_name2.hdi`; `output/captures/pbN2_page2..3.png` | disassemble the dialogue draw path, or a longer probe matrix |
| Rewritten records ending `5C 65` can draw half-width `¥e`; slot `0xBF` draws the correct `」` | confirmed | `VA_probe565d.hdi`, `VA_probe565e.hdi` (same 22-char line: `5C 65`→`¥e`, `BF`→`」`) | why shipped records still show `」` with `5C 65` |
| `0x12` never appears inside a text record in the shipped data | confirmed | full scan | test inline `0x12` to see if it breaks a line |
| A `salto` after a full page closes that page and does **not** add a blank page | confirmed | 152 such saltos in the shipped script; block 1 page 2 (4 lines) → page 3 with one keypress; `es1v2_page2..3.png` | — |
| The workbook `espanol` column is a complete import path | confirmed | `--xlsx` build of block 1 is byte-identical to the verified JSON build (same image SHA-256) | — |
| The `M.EXE` prologue is two verbatim SJIS blocks and can be patched in place | confirmed | `tools\inject_prologue.py`; unpacked diff confined to `0xAC19-0xAF43` and `0xBD51-0xBDEA` | — |
| The prologue renders in Spanish with accents, and the game continues normally | confirmed | `output\captures\pv_07.png` (`“Biodroga”`), `pv_16.png` (last page), `pv_18.png` (scene) | — |
| Prologue display order is interleaved, not block order | confirmed | pages: A0–A3; A4,B2,A5–A9; B3,A10–A11,B4; A12–A15,B5 | B0/B1 usage |
| The reduced budget applies only to the line that shares the name; later lines use the full 34 cells | confirmed | `b2f_page12.png`: `MURAKUMO` / `No escupas... Esto es` / `mi identidad, y no pienso` / `cambiarla.`; `b2_prologue4.png` (record 4 at 29 cells) | — |
| Blocks 1–2 (records 0–51) render in Spanish in one image together with the Spanish prologue | confirmed | `output/test/VA_es_block2_prologo.hdi`; prologue `plg2_06.png` / `plg2_08.png` / `plg2_10.png`; dialogue `b2f_page02..18.png` | next block starts at record 52 |
| Record 12 needs its own `」` (the source ends in slot `0xBF`, not `5C 65`) | confirmed | `b2_page02.png` renders `MURAKUMO「¡Hola!」` | — |
| A `vacio` record draws a blank line and counts as an advance | confirmed again | `b3_page20.png`: rows 366/386 = Kenzou's two lines, 405 blank, 425 = record 60 line 1 | — |
| The engine can flash a Japanese scene/command label during a scene change, outside `CMD00.TXB` | unknown (observed once) | `b3_page22.png`: `とにかくササメ局長の所へ行く` / `どこかへ ササメ局長の所へ行く`, then the next page is normal Spanish on the new background; the exact SJIS string is not in the TXB and not found verbatim in the extracted files | reproduce on the original image; locate in `CMD00.SCB`/`VEM486`/`GDATA.LIB` |
| `M.EXE` holds a **second text block** (prologue narration + prompts, plain SJIS, NUL-separated) | confirmed and localized | text at dump `0xAC1D`, now patched | — |
| `0x1A` prefix (213 records), `0x21 22` (1), `0x23 24… 25` (20) | unknown / inferred visual effect | byte contexts; T1 glyph dump | screenshot the corresponding record |
| No accented Latin or `¿ ¡` in JIS X 0208 | confirmed | exhaustive CP932 scan (16 target chars: none encodable) | accent font (below) |
| DOSBox-X draws PC-98 text from `FREECG98.BMP` unless `FONT.ROM`/FONTX2 is supplied | confirmed | emulator log: `FONT.ROM not found` → `ANEX86.BMP/FREECG98.BMP font loaded` | — |
| BMP cell for JIS code (ku, ten) is `x = ku*16`, `y = (ten+0x20)*16` — a transposed grid | confirmed | six glyphs (午前新木場国時) matched cell-by-cell against the display | — |
| 16 Spanish glyphs in ku 85 render in the game, with Japanese text unaffected | confirmed | `evidence/shot_accent_font.png`, `evidence/ACCENT-FONT.md` | — |
| The accent font only exists inside the emulator; real PC-98 kanji ROM is fixed | confirmed (by design) | DOSBox-X loads the BMP at startup; the game stores no glyphs | decide whether hardware support is required |

## Gates and audio

| Gate | Status |
|---|---|
| G0 source / target / environment | **passed** — DOSBox-X PC-98 installed and running |
| G1 container and file inventory | **passed** |
| G2 original reference build | **passed** — boots to the title and the first scene |
| G3 data format + unmodified round-trip | **passed** (byte-exact) |
| G4 one minimal localized screen | **passed** — Spanish lines displayed in-game, fixed and variable length |
| G5 hardware port / sound branch | not applicable by user direction (no port) |
| G6 scale-up translation + regression | **in progress** — page/line model measured, importer automated (JSON or workbook `espanol`), blocks 1–3 (records 0–74) built and verified in-game (`output/test/VA_es_block3.hdi`, with the prologue on top in `VA_es_block3_prologo.hdi`), `M.EXE` prologue localized and verified; the full 5,520-record script is not translated yet |
| G7 handoff-ready build | not started |

Audio and graphics: untouched. `VA_PCM__PPC` is ADPCM data for PMD 4.4,
`VA_M01.M`…`VA_M21.M` are PMD modules, `GDATA.LIB` is a `GA00` archive of 54
`GF0` 640×400 images. No audio profile has been measured, so none is claimed;
`AUDIO-PROFILE.json` stays absent until a real playback reference exists.

## Earlier experiment: a record can grow

Hypothesis: one record can **grow** and the engine still shows the correct text
for the following records.

Input: record 0 (`0x000000`, 42 bytes)
`午前０時５０分　ボクは新木場のインターで首都高速をおりて`
→ `SON LAS 0:50. VOY HACIA LA AUTOPISTA POR EL ACCESO DE SHINKIBA.`
(115 bytes, no padding). `CMD00.TXB` rebuilt 106,376 → 106,449 bytes; the file's
directory-entry size updated at image offset `0x10B880 + 28`; still 26 clusters.

Result (`tools/inject_var.py`, `output/test/inject_var_report.json`):

```
record 0: 42 bytes -> 115 bytes (+73)
record 1 old offset 0x2B -> new offset 0x74; text unchanged: True
read-back bytes identical: True        record count preserved: True 5520
other files changed: none
image bytes changed: 104912, all inside the TXB clusters + the 4 size bytes
```

On screen (`evidence/shot_patched_varlen.png`): the Spanish line is displayed
and the second line is still `国道ルート３５７を呼び出しを受けた場所へ車を走らせていた。`
The long line runs past the right edge of the text box — the engine does not
wrap, which is the new constraint for the importer.

Nothing about RNG, waits, stats or reference playthroughs was touched.

## Last experiment: page model, speech close, block 1

Full measurements in `evidence/PAGE-MODEL.md`; probe images in `output/test/`,
captures in `output/captures/`. All of it was read off the running game.

1. **Line width = 34 cells** (16 px pitch). The engine does not wrap: a 60-cell
   record kept drawing past the frame. Lines must be split by the importer.
2. **Page = 4 line advances**, then it flushes; a `0x12` record flushes at once.
   Extra records are inserted safely (verified twice: `VA_insert.hdi`,
   `VA_insert2.hdi`), so no `CMD00.SCB` edit is needed for extra lines.
3. **Speech close.** A rewritten record ending `5C 65` drew half-width `¥e`.
   On the same page, at the same line length, the 1-byte slot `0xBF` drew the
   correct `」` (`VA_probe565d.hdi`, `VA_probe565e.hdi`). The importer's default
   closer is therefore `bf` (`--closer {5c65,bf,none}`).
4. **Name line.** The engine draws `NAME「` and then decides whether the first
   text record fits. Measured: a 16-byte name merged 12 full-width cells but
   pushed 7 and 13 to the next line, so the rule is not simply a length budget;
   it stays an open question. The importer budgets only the **first** line as
   `34 - (nombre_es + 1)`; every following line uses the full 34 cells (the name
   is drawn once). When the engine does not merge, the name keeps its own line
   and the text starts below, so no text is lost and the rest of the record uses
   the whole box (`b2f_page12.png`).
5. **Block 1 in Spanish** (`output/test/VA_es_block1_v2.hdi`, SHA-256
   `A9FFD76ABBC4E7459DEE5E088A86C06DEDD05A41079FA01E2BB5E8E86D43362B`):
   `CMD00.TXB` 106,376 → 107,053 bytes, 26 → 27 clusters (one allocated, both FAT
   copies), 5,520 → 5,530 records, all other 88 files identical, read-back
   identical. Verified on screen: pages 2–4 render full-size Spanish, text
   continues across page breaks and page 3 ends `Vaya forma de avisarme. 」`
   with no `¥e` (`es1v2_page2..4.png`).
6. **Block 2 in Spanish** (records 19–51: the scene with Kenzou at the murder
   taxi). Work split in `work/es_block1.json` + `work/es_block2.json`, merged to
   `work/es_blocks_1_2.json`. Build `output/test/VA_es_block2.hdi` (SHA-256
   `F6E30650BFE81F68C24014AEEAE1E1620B446C86F89F4DDAB6834224189C8C1D`):
   `CMD00.TXB` 106,376 → 108,108 bytes, 5,520 → 5,546 records, one new cluster,
   read-back identical, no other file changed. `M.EXE` prologue applied on top:
   `output/test/VA_es_block2_prologo.hdi` (SHA-256
   `D9F293B9CF4DBD5F9E4C50F5E1C1F4F4409378418E71199B3CE4D892BC497039`).
   Verified on screen (`b2f_page02..18.png`): accents, `¿ ¡ “ ” ☆`, the `」`
   closer on speech records, the name lines and the full 34-cell width. The
   prologue in the same image also renders in Spanish (`plg2_06.png`,
   `plg2_08.png`, `plg2_10.png`: `Sombras de la tecnología`, `“Biodroga”`,
   `Cirugía prohibida:`, `testículos`). Two translations were re-cut after the
   first pass because they left `Capital.` and `identidad,` alone on a
   line/page; both now fill their page.
   `M.EXE` is patched through `tools/inject_prologue.py --base ... --out ...`.
7. **Block 3 in Spanish** (records 52–74: Kenzou points to the taxi,
   Murakumo walks off, the District 13 slum, arrival at the taxi). Text in
   `work/es_block3.json`, merged into the single source
   `work/es_blocks_all.json` (`tools/merge_blocks.py`). Build
   `output/test/VA_es_block3.hdi` (SHA-256
   `68E885DA26A502F0CCD5E54D44D04A9A9AA1F958159FC4AEF16BDF5405EECD01`):
   `CMD00.TXB` 106,376 → 108,951 bytes, 5,520 → 5,558 records, 26 → 27
   clusters, pages 1,676 → 1,686, 107,691 image bytes changed, **0 outside**
   the TXB clusters + size field, no other file changed. Prologue on top:
   `output/test/VA_es_block3_prologo.hdi` (SHA-256
   `570F02F7D0EFA50DB70D6EA5598E1BE393067EA8307A86450AEAE4DA5ABEC6DD`).
   Verified on screen (`b3_page18..27.png`): `señala`, `☆`, `「」`, the blank
   line from the `vacio` record (`b3_page20.png`), and full 34-cell lines.
   During the scene change a transient Japanese label appeared
   (`b3_page22.png`), documented as an open source.

## Rejected options

* Treating the 1-byte range as JIS X 0201 katakana — rejected: decodes to
  `ﾊｺﾍｩ｢`, while the frequency table decodes to `ボクは` etc.
* Treating `0x41–0x5A` as literal ASCII — rejected: gives `インGー` / `呼びYし`,
  table indices give `インター` / `呼び出し`.
* Guessing the HDI geometry from header fields — rejected in favour of the BPB
  at `0x9400` (validated, `problems []`).
* Splitting text on `0x7D` — forbidden: it is the most common non-FF byte
  because XOR-0xFF turns `0x82` (hiragana lead) into `0x7D`.
* Assuming a fixed-length slot per record — rejected by the runtime test: the
  engine re-indexes records, so growth is allowed (and necessary).

## Accent font (done)

Confirmed 2026-11-16 and documented in full in `evidence/ACCENT-FONT.md`.

The lever is DOSBox-X's `pc-98 anex86 font` setting, which replaces the bundled
`FREECG98.BMP` (Anex86 2048×2048 1-bit grid). The grid is **transposed**: a JIS
code (ku, ten) lives at cell `col = ku`, `band = ten + 0x20`, i.e. pixel origin
`(ku*16, (ten+0x20)*16)`. `INT 18h AH=14h` indexes it as
`((dl & 0x7F) * 128 + ((dh - 0x20) & 0x7F)) * 32`.

`tools/make_accent_font.py` copies the stock BMP, paints 16 glyphs into the
empty JIS ku 85 (ten 1–16, Shift-JIS `EB40`–`EB4F`) and writes
`output/font/FREECG98_ES.BMP`. The shapes are built from the font's own
full-width Latin and punctuation cells, so the stroke weight matches; capitals
are shifted two rows down to make room for the accent, and `¿ ¡` are 180°
rotations of the stock `？ ！`. Only 335 bytes change, all inside the 16 cells.

`tools/inject_font_test.py` then writes a test line using those codes into
record 0 (`áéíóú ñü ÁÉÍÓÚ ÑÜ ¿¡ 2080`, 45 bytes) and rebuilds the image
(106,376 → 106,379 bytes; size field at `0x10B880 + 28`; record 1 untouched).
Booted with `work\run\va_font.conf`, the line renders with every accent and the
Japanese line below it is unchanged (`evidence/shot_accent_font.png`).

Known limit: this is an emulator-side asset. A real PC-98 has its glyphs in
mask ROM, so hardware support would require the engine to draw its own glyphs
(out of scope). The build must ship the BMP and select it, or accented letters
become blank (the stock file has those cells empty).

## M.EXE prologue (done)

The prologue narration is not in the TXB: it lives in `M.EXE` as plain
NUL-terminated SJIS, in two blocks that are stored **verbatim** inside the
EXEPACK file (identified by exact byte search, since the packed file does not
keep a constant offset):

| Block | In the unpacked image | Lines | Content |
|---|---|---|---|
| A | `0xAC19` | 16 | intro narration, starts with `西暦…` |
| B | `0xBD51` | 6 | continuation (`警察上層部と…`, `『フリー・セックスゾーン』`, `『ボディ・ドラッグ』`, …) |

`tools/inject_prologue.py` translates each line, encodes it as full-width
Shift-JIS pairs (accent glyphs `EB40`–`EB4F`, no 1-byte slot codes) and pads it
with U+3000 to the original byte length, so every following offset is unchanged.
It then writes the patched file into a copy of the image and verifies the
read-back.

Verification:

* The ORIGINAL EXEPACK stub unpacks `work/M_es.exe` exactly like the original:
  the unpacked diff is confined to the two text blocks (788 bytes).
* On screen (`pv_07.png`, `pv_16.png`): `Año 2080…`, `“Biodroga”`,
  `Cirugía prohibida:`, `Uróboros`, `élite`, `“Toan”, policía.`, `Y así nació.`
  render correctly, and the game continues into the first scene (`pv_18.png`).
* The display order is interleaved by the engine, not block order:
  A0–A3 | A4, B2, A5–A9 | B3, A10–A11, B4 | A12–A15, B5.
  Block B lines 0 and 1 do not appear in this path (they are translated anyway).

## Enfoque de traducción por lotes (acordado 2026-11-22)

Hasta ahora se trabajó en bloques de ~25 registros: 3 bloques, 75 registros y
27 páginas verificadas. El resto se hará así:

1. **Unidad de trabajo = escena/lote de 100–150 registros**, no 25. Cada lote
   vive en `work/es_blockNN.json` y cubre una escena completa (un cambio de
   fondo o una conversación cerrada).
2. **Una sola fuente**: los JSON por lote se fusionan con
   `python tools/merge_blocks.py` en `work/es_blocks_all.json`; el libro de
   Excel se regenera como vista, no se edita a mano. El fusionador solo lee
   `es_block<número>.json` y falla si dos lotes dan textos distintos para el
   mismo id.
3. **Construcción**: `tools/import_txb.py --json work/es_blocks_all.json --out
   output/test/VA_es_loteNN.hdi`, y encima el prólogo con
   `tools/inject_prologue.py --base ... --out ...`.
   Regresión comprobada: construir desde `es_blocks_all.json` (52 cadenas,
   ids 0–73) reproduce **byte a byte** `output/test/VA_es_block3.hdi`
   (SHA-256 `68E885DA…EECD01`).
4. **Verificación dirigida**: `--dry-run` ya lista las páginas afectadas; se
   capturan solo esas páginas (más una por cada línea de nombre) en vez de
   recorrer el juego entero. Criterios de aceptación: lectura de vuelta
   idéntica, 0 bytes fuera del TXB, sin `¥e`, sin desbordes de 34 celdas y sin
   palabras huérfanas al final de página.
5. **Coste**: quedan ~3.800 registros traducibles → **~30 lotes** de 120
   registros (frente a ~150 bloques del tamaño anterior) y ~1.650 páginas.

## Next round

1. Primer lote nuevo: **registros 75–200** (llegada al taxi y primera
   conversación con Sasame), en `work/es_block4.json`.
2. Reproducir el rótulo japonés que aparece en el cambio de escena
   (`b3_page22.png`) sobre la imagen original y localizarlo en
   `CMD00.SCB`, `VEM486` o `GDATA.LIB`.
3. Mantener sincronizados los presupuestos del libro: el exportador todavía
   calcula la primera línea con el nombre japonés; la regla real es la del
   importador, `34 - (nombre_es + 1)`.
4. Cuestiones abiertas (no bloquean): por qué `5C 65` dibuja `」` en algunos
   registros reescritos, qué decide la fusión nombre/primera línea, y el
   efecto de los códigos `0x21 0x22` del registro 29.
