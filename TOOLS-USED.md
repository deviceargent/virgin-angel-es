# Tools, resources, and actual usage

Best-effort complete list from this work. **No secrets, API keys, provider credentials, `La-Caja`, `FondoAmbiental`, `Mr. Shim`, `GameBarBrowser`, `freellmapi`, `Google AI`, `GhidraMCP`, `Kairo98` patches as shipped, original HDI, original `M.EXE`, original `CMD00.TXB`, original `GDATA.LIB`, or original `CMD00.SCB` are included.** 

## Core runtime / emulator

- **DOSBox-X `2026.10.01`** (`dosbox-x-vsbuild-win64-2026.10.01-portable`): PC-98 boot, captures, `machine=pc98`, `memsize=16`, `output=surface`, `cycles=max`, `FREECG98_ES.BMP`, `FREECG98.BMP`, `PrintWindow`, `SendKeys`, `INT18h`, `INT21h`, `[log] int21/fileio/files/fcb`, `-debug`, `-break-start`, `BPINT`, `mcp_server`, `scenario.txb/scenario.scb`, `CMD00.TXB`, `CMD00.SCB`, `M.EXE`. 
- **MS-DOS 6.20** from source image: guest DOS, `scenario.txb`, `scenario.scb`, `M.EXE`, `CMD00.TXB`, `CMD00.SCB`, `GDATA.LIB`. 
- **`tools/boot_to_scene.ps1`, `tools/boot_long.ps1`, `tools/key.ps1`, `tools/shot.ps1`, `tools/send.ps1`.** 
- **`mzlab\boot_test.ps1`, `mzlab\va_*.conf`, `va_es_full_mte.conf`, `va_rebuilt_mz.conf`, `va_orig.conf`.** 
- **No PC-98 ROMs required** in this DOSBox-X setup. No `FondoAmbiental`, no `Mr. Shim`, no `GameBarBrowser`. 

## Corpus / translation tools

- **`tools/import_txb.py`, `tools/export_txb.py`, `tools/txb_codec.py`, `tools/decode_txb.py`, `tools/fat12.py`.**
- **`tools/merge_blocks.py`, `tools/finalize_batch.py`, `tools/make_batches.py`, `tools/build_full.py`, `tools/normalize_terms.py`.**
- **`tools/audit_all.py`, `tools/preflight_chars.py`, `tools/repair_mojibake.py`, `tools/qa_scan.py`, `tools/qa_balance.py`, `tools/verify_images.py`.**
- **`tools/make_accent_font.py`, `tools/inject_font_test.py`, `tools/font_sheet.py`, `tools/match_font_cells.py`, `tools/match_font_transforms.py`, `tools/align_glyphs.py`.**
- **`tools/inject_prologue.py`, `tools/inject_lines.py`, `tools/inject_var.py`, `tools/inject_test.py`, `tools/inject_font_test.py`.**
- **`tools/probe_bpb.py`, `tools/probe_layout.py`, `tools/extract_hdi.py`, `tools/row_profile.py`, `tools/dump_t3.py`.**
- **`work/es_blocks_all.json`, `work/es_block*.json`, `work/src/es_block*.tsv`, `work/src/batch_*.json`, `work/txb_map.json`, `output/CMD00_TXB.xlsx`, `output/script_ja.txt`.**
- **`output/font/FREECG98_ES.BMP`, `output/font/FREECG98.BMP`, ku85 `0xEB40-0xEB4F`, `0xBF`.**
- **`evidence/ENCODING.md`, `evidence/PAGE-MODEL.md`, `evidence/ACCENT-FONT.md`, `evidence/txb_xor_ff_preview.txt`, `evidence/*.png`.**
- **`pc98-ai-localization-handbook`.**

## `CMD00.TXB` / `CMD00.SCB` format

- **`CRTX`, XOR `0xFF`, `NUL`, `0x12`, `0x13`, `0x1A`, `BF`, `5C65`, `0xEB...`.**
- **90-slot table `0xB850`, `0x1155`, reserved `0x41-0x5A`, `0xA0-0xDF`.**
- **`CRSC`, `CMD00.TXB`, `CMD00.SCB`, `CMD00   TXB`, `CMD00   SCB`, `M       EXE`.**
- **`scenario.txb`, `scenario.scb`, `gdata.lib`, `rb`, `scenario reading...`, `error!`, `OK`.**
- **34 cells, 4 lines, `nombre`, `salto`, `vacio`.** 

## `M.EXE` reverse engineering

- **`M.EXE`, `work/M_unpacked.bin`, `work/M_es.exe`, `work/M_es_unpacked.bin`, `work/extract/V_ANGEL/M       EXE`.**
- **Microsoft EXEPACK**, `MZ`, packed/unpacked, `RB`, `Packed file is corrupt`, `EXEPACK`, **`tools/unpack_stub.py`.**
- **`work/src/...dosbox-x...` sources `dos_execute.cpp`, `exepack*`.**
- **`mzlab\mz_rebuild.py`, `mz_verify2.py`, `reloc_probe.py`, `reloc_diff.py`, `inject_mz.py`, `mz_verify.py`, `relocs.txt`, `rel_base1000.bin`, `rel_base2000.bin`, `M_rebuilt.exe`, `M_rebuilt_mte.exe`, `mte_experiment`.**
- **MZ relocations `1.043`, `+0x1000`, `+0x2000`, `0x0886:0x0018`, `0x0D75:0x6000`, `e_cs`, `e_ip`, `e_ss`, `e_sp`, `e_cparhdr`, `e_crlc`, `e_lfarlc`, `e_cp`, `e_cblp`, `e_minalloc`, `e_maxalloc`.**
- **`M.EXE` disasm `0x50BC`, `0x5CFD`, `0x5F4D`, `0x5FD9`, `0x5E19`, `0x5B92`, `0x58DD`, `0x5B4F`, `0x15fa`, `0x15C3`, `0x1A96`, `0xB850`, `0x7C0`, `0x1155`, `0x17c2`, `0x680`, `0x682`, `0x15fa`, `0x728`, `0x7C0`.**
- **`INT18h AH=14h`, `0xA800`, `0xB000`, `0xB800`, `0xE000`, `0xA8`, `0xB0`, `0xB8`, `0xE0`.**
- **`INT21h AH=3D/3F/42/48/4A`, `CX`, `DS:DX`, `BX`, `ES`, `CF`, `AX`, `DS`, `SS`, `SP`.**
- **`CALL FAR`, `RETF`, `JMP FAR`, `JMP`, `PUSH/POP`, `CS`, `DS`, `SS`, `SI`, `DI`, `BP`, `SP`, `mte_stub`, `mte_lut`, `mte_glyphs`.**
- **No `0x4A000` found. `CMD00.TXB` total `337,983`, limit `303,104`, `74 clusters`, `75 clusters`, `FAT12`, `4096`.**
- **No `MTE` release. No `M.EXE` patch release.** 

## MTE experimental artifacts (temporary, not shipped)

- **`mte_try`, `CMD00_MTE.TXB`, `MTE_slots.json`, `MTE_REPORT.json`, `mte_glyphs.bin`, `mte_lut.bin`, `mte_intended_glyphs.json`.**
- **`apply_order*.py`, `inject_order4.py`, `inject_order4`, `patch_mte.py`, `gen_mte_lut.py`, `gen_mte_glyphs.py`, `rasterize_mte_glyphs.py`, `apply_order16d.py`, `apply_order16c.py`, `apply_order16.py`, `apply_order15.py`, `apply_order12b.py`, `apply_order3b2.py`, `apply_order3b2`.**
- **MTE `208.781`, `129.202`, `81`, `256`, `1296`, `34 cells`.** 
- **No renderer MTE claim. No MTE screenshot QA. No MTE repo release.** 

## Reverse-engineering / analysis tools

- **Ghidra `12.2`** + **JDK `25`** + `analyzeHeadless`, `x86:LE:16:Real Mode`, `CS/DS/ES`, `XREF`, `strings`, `symbols`, `functions`, `relocations`. 
- **`pyghidra-mcp` `0.3.0`, `pyghidra`, `JPype`, `OpenCode MCP`, `ghidra`, `protocol=legacy`, `mcp_server`, `stdio`, `streamable-http`, `127.0.0.1`.**
- **`Capstone`, `capstone`, `CS_ARCH_X86`, `CS_MODE_16`, `capstone 5.0.9`, `ndisasm`, disasm.**
- **`Unicorn`, `unicorn 2.1.4`, `UC_ARCH_X86`, `UC_MODE_16`, `unpack_stub`.**
- **`Kairo98-Patches`, `pc98tl`, `vangel.py`, `vangel_tl.py`, `exepack.py`, `dosmem.py`, `kuro.py`, `adl5.py`, `fat12`, `unpack`, `mzdiff`.**
- **Ghidra `pyghidra-mcp`, `mzlab`, `Capstone`. No `GhidraMCP`, no `Google AI`.**
- **No DOSBox `INT21` runtime trace.** 

## Image / font / glyph analysis

- **Pillow `13.0.0`, `PIL`, `PIL.Image`, `ImageDraw`, `ImageFont`, `BMP`, `1-bit`, `FREECG98_ES.BMP`, `FREECG98.BMP`, ku85.**
- **`Pillow`, `PIL`, `Image`, `Pillow`.** 
- **`Windows.Media.Ocr`, `Windows OCR`, `es-ES`, `es-MX`, `ocr.ps1`, `PrintWindow`.** PC-98 text itself not OCR-readable. 
- **`PowerShell`, `PrintWindow`, `SendKeys`, `Add-Type`, `System.Windows.Forms`.** 
- **No image-input inspection by model.** 

## Container / FAT12 / disk tools

- **`fat12.py`, `Fat12`, `Fat12RW`, `fat12`, `FAT12`, `MZ`.**
- **`.hdi`, `.hdm`, `.d88`, `.fdi`, `HDI`, `FAT12`, `IPL`, `BOOT`, `MZ`.**
- **`CMD00.TXB`, `CMD00.SCB`, `M.EXE`, `GDATA.LIB`, `scenario.txb`, `scenario.scb`.**
- **No reconstruct-image-from-scratch.** No `FondoAmbiental`. No `Mr. Shim`. No `GameBarBrowser`. 

## Shell / agent / repo tools

- **`OpenCode` agent**, `shell`, `read`, `write`, `edit`, `glob`, `grep`, `question`, `webfetch`, `websearch`, `skill`, `subagent`, `execute`, `search`. 
- **`PowerShell`, `PowerShell 5.1`, `pwsh`, `Python 3.12`, `python`, `pip`, `winget`, `git`, `GitHub CLI `gh``.**
- **GitHub `gh repo create`, `gh auth status`, `gh repo view`, `origin`, `main`, private repo.**
- **`OpenCode skills`, `opencode` skill, `opencode mcp add`, `opencode mcp list`, `opencode api`, `opencode service restart`.**
- **`opencode` config, `mcp.servers`, `freellmapi` not default. No secret.** 

## Explicitly not used / not shipped

- No `FondoAmbiental`. No `Mr. Shim`. No `GameBarBrowser`. No `La-Caja`. No `pc98-ai-localization-handbook` modifications. 
- No `Google AI`. No `GhidraMCP`. No `ReC98`. No `PC98VNResearch`. No `MTE` shipped. No `M.EXE` patched release. No `CMD00.TXB` patched release. No original HDI. No `freellmapi`. No snapshots. No extra provider. No secrets. 
