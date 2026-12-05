# Virgin Angel PC-98 — status, reverse-engineering notes, and operability

## Objective

Spanish localization of **Virgin Angel (Crystal Soft, 1995)** for **native PC-98**, not IBM DOS. 

**Current status: `CMD00.TXB` full Spanish is mechanically built and round-trips; the full image is NOT yet boot-verified, visually QA-complete, merged, or published as a finished release.**

No retranslation, no shortening, no text loss is claimed. No original game image or `M.EXE` is modified. `FondoAmbiental`, `Mr. Shim`, and `GameBarBrowser` are not part of this project. `pc98-ai-localization-handbook` is separate.

## Source and delivery

- Source `.hdi`: 10,479,616 bytes, SHA256 `3FA3320DE1A6E73E37FD3BD3E4F12403602BA9ADFDD7D9EED7C310ED3C97ECE2`.
- Original `M.EXE` SHA256 `a09e8bdcb3bdf8faac9ac3f84d349e532d765df5feb980197dcab10ba9bce570`.
- Original `CMD00.TXB` SHA256 `64ada224078b0cbcdfbc36005657c6d9453553d4ed28d6681626f59652668d99`.
- Work on **copies**; verify original hashes; FAT12 in-place injection; no image rebuilt from scratch.
- Runtime: **DOSBox-X 2026.10.01 PC-98**, `machine=pc98`, `memsize=16`, `cycles=max`, `output=surface`.
- Accent font: `output/font/FREECG98_ES.BMP`; 16 Spanish ku85 glyphs. No PC-98 ROM is required in this DOSBox-X setup.
- Boot: BIOS fixed-disk menu → `1:MS-DOS 6.20` → sound `2` → mouse `Y` → title → `{ENTER}`.
- Scripts: `tools/boot_to_scene.ps1`, `tools/key.ps1`, `tools/shot.ps1`, `tools/boot_long.ps1`.
- No `FondoAmbiental`, no `Mr. Shim`, no `GameBarBrowser`, no `La-Caja`, no extra provider, no secrets.

## Mechanics verified

### Corpus

- `CMD00.TXB`: `CRTX`, **XOR `0xFF`**, `NUL`-terminated records; controls `0x00`, `0x12`, `0x13`, `0x1A`, `BF`, `5C65`, `0xEB...`.
- `CMD00.TXB` original **106,376**; full Spanish **337,983**; **5,520 → 9,242 records**; **3,845/3,845** translatable strings.
- **34 cells/line**, 1-byte fullwidth/kana slots + 2-byte Shift-JIS, **4 lines/page**, `0x12` page break, `0x13` speaker, sequential inserted records, **`0xBF` closer**.
- Reserved `0x41-0x5A`, `0xA0-0xDF`; no raw ASCII. `0xBF`, not `5C65`, for rewritten speech close.
- `tools/import_txb.py`, `tools/txb_codec.py`, `tools/merge_blocks.py`, `tools/audit_all.py`, `tools/preflight_chars.py`.
- Full build read-back identical; no other files changed; `CMD00.SCB` need not change; no per-string truncation.
- `CMD00.SCB` has no verified `uint16/32` pointer table; `scenario.txb`, `scenario.scb` are strings in `M.EXE`, not files; `CMD00.TXB`, `CMD00.SCB` on disk; `CMD00   TXB` FAT 8.3.
- **`CMD00.TXB` is data, not machine code.**
- `CMD00.SCB`: `CRSC`, count kept; not a pointer table.

### `M.EXE`

- **Microsoft EXEPACK-packed MZ**, 54,504 bytes, real entry `0886:0018`, `SS:SP=0D75:6000`, **1,043 MZ relocations**.
- `tools/unpack_stub.py`; `work/M_unpacked.bin`, raw x86-16, 163,840 bytes, no MZ. `M_unpacked` no `CMD00`, no `0x4A000`.
- `0xB850`: 90-entry table. `0x5B92` uses `ES=word[0x15fa]`, `ES[code*4+0x7C0]`, `seg:off`, 16-byte glyph.
- `0x50BC` → `0x5E19`/`0x5CFD`, `0x5D12`, `0x5F4D`, `0x5FD9`; `0x58DD`, `0x5B4F`, `[0x17c2]`, `[0x680]`, `[0x682]`.
- **`M.EXE` original `VA_es_full_mte` is untouched**; experiments are temporary.
- **No `0x4A000` found in `M.EXE`.**

### Container

- HDI PC-98, `MZ`, FAT12; header `0x1000`, BPB `0x9400`, cluster **4096**, `M       EXE`, `CMD00   TXB`, `CMD00   SCB`, `GDATA.LIB`.
- `tools/fat12.py`; injection preserves IPL/boot sector; `read-back identical`, `problems []`, no other files changed.

## Reverse-engineering findings

### Boot-blocker ceiling

- Not per-string. Not `CMD00.SCB`. Not total HDI. Not `M.EXE` patching required. 
- **`CMD00.TXB` total size**: full Spanish `337,983`, limit **`303,104` = `0x4A000` = 74 × 4096**, overflow **34,879**.
- `74 clusters` works; `75` fails; no literal `0x4A000` in `M.EXE`. 
- Mechanism inside `M.EXE` remains **not proven**. 

### K=4656 verified partial

`VA_es_74clusters.hdi` / `VA_303041.hdi`: `K=4656`, **8,690 records**, `CMD00.TXB 303,041`, **74 clusters**, **3,192 applied / 653 left out**. Boot title/scene verified once. **Not full objective.**

### MTE experiments (not boot-render verified)

- `mte_try`: `CMD00_MTE.TXB` **208,781**, savings **129,202**; `MTE_slots.json`; `mte_glyphs.bin`, `mte_lut.bin`.
- **81** `mte_lut` entries; `mte_glyphs` `81*16=1296`.
- 16 accented + 65 pairs; 34-cell MTE pair = 1 visual cell.
- No MTE render claim. `M_rebuilt_mte` `0x5F44`, `CALL FAR`, `RETF`, register-preservation experiments **not a shipped patch**. 
- `mte_glyphs` rendering **not** claimed legible on PC-98. 

### `M_rebuilt` control

`M_rebuilt.exe`, `mz_rebuild.py`, `mz_verify2.py`, `inject_mz`, `mzlab`. `M_rebuilt` no-patch control boots title/scene. `mz_verify2`: `MZ sites == recovered`, **0 diffs at +0x1000 / +0x2000**. No patch `M.EXE`. 

### Ghidra/OpenCode notes

Ghidra 12.2 + JDK25 + `pyghidra-mcp` + `MCP` were installed in a previous session, but `ghidra` is not available in this session. No claim `ghidra_*`. `M.EXE` original imported previously; `M_unpacked` raw no loader. `Capstone` used. **No DOSBox `INT21` runtime trace**; `[log] int21` not enough. No hardware issue. No `FondoAmbiental`, no `Mr. Shim`, no `GameBarBrowser`. 

## Full-status honesty

**Not complete.** `VA_es_full.hdi` `CMD00.TXB 337,983/83 clusters`, `read-back identical`, no other file changed. But full boot is not achieved in original `M.EXE` without shortening/patching. `VA_es_full_prologo.hdi` not full boot QA. Visual QA not complete. No merge/push. 

No retranslate, no shortening without approval. No `MTE` release. No `M.EXE` patch release. No GitHub release. 

## Decisions

1. **No silent `M.EXE` patch.** `M.EXE` patch requires original backup, relocation preservation, rebuild/read-back, boot, QA. 
2. **No silent shortening.** Partial K=4656 only as a verified 74-cluster control. 
3. **No MTE claim.** `MTE` measured, not rendered. 
4. **No `CMD00.SCB` edit.** 
5. **No `FondoAmbiental`. No `Mr. Shim`. No `GameBarBrowser`.** 
6. **No extra providers. No `La-Caja`. No secrets. `freellmapi` not default.** 
7. **No snapshots.** 
8. **No merge/publish** until full boot + visual QA. 

## Next concrete test

`M_rebuilt` control boots. Hook experiments `0x5CFD`, `0x5F4D`, `0x5FD9` not shipped. Need **`0x5F44` instrumentation** and `SS:[bp-0x20]`, `AX/BX/CX/DX/SI/DI`, `DS/ES`, `CS`, `SS:SP`, `CF`, `AL`, `DX`, `INT18 AH=14`, `MTE slot`, `mte_glyphs`. Then `M_rebuilt_mte` + `CMD00_MTE.TXB`, `read-back`, boot, `2`/`Y`, first dialogue, render check, QA. 

## License / copyright

Original game assets are not relicensed. This repository documents translation/patch work. User retains responsibility. **Not a distributable commercial patch.** No original `.hdi`, `M.EXE`, `CMD00.TXB`, `GDATA.LIB`, `CMD00.SCB`, `FREECG98`, or `FondoAmbiental` files are included.
