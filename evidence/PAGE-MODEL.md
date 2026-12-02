# Page, line and speech-close model (measured in-game)

All statements below were measured by patching `CMD00.TXB`, booting the image in
DOSBox-X PC-98 mode and reading the screen. Probe images live in
`output/test/` and their captures in `output/captures/`. Nothing here was
inferred from the byte stream alone.

Boot helper: `work/boot_pages.ps1 -Conf <conf> -Prefix <name> -Pages N` walks
the prologue, logo and dialogue pages and saves one capture per page.

## Line

| Property | Result | Evidence |
|---|---|---|
| Visible cells per line | **34** (16 px pitch) | ruler record, `VA_wrap.hdi` / `wrap_adv_5.png` |
| Engine wrapping while drawing one record | **none** — a 60-char record kept drawing past the frame | `wrap_adv_5.png` |
| Where a line break can happen | only **between records**: at the start of a record the engine decides whether it fits the current line | `VA_probe_name*.hdi` |
| Line advance per text record | 1 | page captures |
| Empty record (`vacio`) | advances one blank line | `VA_pages.hdi` |
| Speech record (`0x13 name`) | draws `NAME「` on the current line, does **not** advance | original page 2 |

Consequence for the importer: Spanish text must be pre-wrapped to 34 cells per
line and split into extra records; the engine will not wrap it.

## Page

| Property | Result | Evidence |
|---|---|---|
| Lines per page | **4** line advances, then the page flushes | `VA_pages.hdi`, `es1v2_page2..4.png` |
| `0x12` record (`salto`) | flushes the page immediately | original page 2/3, all captures |
| Records per page | not limited; only line advances count | record 4 of block 1 spans pages 2–3 |
| Text lost at a page break | none observed | `amanecer.` continues at the top of the next page |

`nombre` records do not count as an advance when the following text merges on
the same line. When the engine does not merge (see below), the name consumes a
line and the page holds one line less.

## Record insertion

Records are read sequentially, so extra records can be inserted without touching
`CMD00.SCB`:

* `VA_insert.hdi` — one record inserted before index 1; full order preserved over
  5 pages.
* `VA_insert2.hdi` — one record inserted before index 3; full order preserved.

`tools/inject_lines.py --insert-text/--insert-bytes` performs the insertion and
verifies the resulting record list.

## Speech close: `5C 65` vs the `」` slot

The shipped script ends 375 speech blocks with the two bytes `5C 65`; 336 of
them follow a 1-byte slot code and 38 follow a 2-byte character, so the marker
is not tied to the preceding character class.

In-game finding: a **rewritten** record that ends in `5C 65` does not always
render `」`:

| Record | Bytes before the end | Rendered |
|---|---|---|
| shipped record 6 | `... 55 5C 65` | `」` |
| Spanish block 1, rewritten record | `... 81 44 5C 65` | `¥e` (half-width) |
| probe `VA_probe565d.hdi`, 3 identical 22-char lines | `5C 65` | `¥e` |
| same probe | `BF` | **`」`** |
| same probe | `A5 5C 65` | `¥e` |

`0xBF` is the 1-byte slot for `」` (slot index 0x1F; slot codes are `0xA0+i` for
i < 64 and `0x41+i-64` above). It renders the correct full-width glyph on the
same page, at the same line length, where `5C 65` renders `¥e`.

Why the engine still shows `」` for some rewritten records is **not** settled
(short probe records render with compressed pitch, which makes them unreliable
witnesses). The importer therefore offers `--closer {5c65,bf,none}` and the
verified build uses `bf`.

## Name line (open)

The engine draws `NAME「` and then decides whether the first text record fits on
the same line. Measured with a `MURAKUMO` name (16 bytes + `「`):

| First text record | Cells / bytes | Merged? |
|---|---|---|
| `ABCDEFGHIJK` | 11 / 22 | yes |
| `KLMNOPQRSTUV` | 12 / 24 | yes |
| `Aaah...` | 7 / 14 | **no** |
| `Aaah... justo` | 13 / 26 | **no** |
| `ABCDEFGHIJ` with name `KENZO` (10 B) | 10 / 20 | yes |

The 7-cell case breaking while the 12-cell case merges rules out a pure
length budget, so the exact rule is still unknown. The importer budgets the
first line as `34 - (nombre_es + 1)`, which always fits; when the engine does
not merge, the name keeps its own line and the text starts below (cosmetic, no
text is lost).

Only that **first** line uses the reduced budget. Every following line of the
same record uses the full 34 cells, because the name is drawn once; verified
in-game with `MURAKUMO` (`b2f_page12.png`): the page reads `MURAKUMO` /
`No escupas... Esto es` / `mi identidad, y no pienso` / `cambiarla.`, while the
earlier all-lines-25 wrap left `identidad,` alone on a line.

## Short-record rendering quirk

Probe records of 3–6 characters are sometimes drawn with a compressed
horizontal pitch (overlapping glyphs) instead of the normal 16 px advance, even
when the surrounding page is normal. Realistic line lengths (20+ cells) always
rendered normally. Use realistic lengths when probing the renderer.

## Open questions

1. What exactly decides `5C 65` → `」` vs `¥e` in a rewritten record.
2. What decides the name/first-line merge.
3. Whether `0x12` ever breaks a line inside a record (it never appears inside a
   record in the shipped data).
