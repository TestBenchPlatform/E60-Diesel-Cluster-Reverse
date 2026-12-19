# Icon Injection Plan & Image Requirements

Firmware: `9135270S.0pa` → `resources/sprite_output/9135270S.bin` (base `0xF80000`)
Icon format reference: `resources/sprite_output/FINDINGS.md`

---

## 1. Image requirements for new icons

| Requirement | Specification |
|---|---|
| Canvas size | **Exactly 56 × 56 px** (standard icon set; other sizes need different record types — see §5) |
| Color depth | **4 gray levels, 2 bpp**: `0` = black ink, `1` = dark gray, `2` = light gray, `3` = white background |
| Background | Must be pure white (level 3). Transparent areas in source images → white |
| Anti-aliasing | Gray levels 1–2 allowed **only** on edges/curves; keep shapes bold — the LCD is monochrome and grays get dithered at draw time |
| Input format | PNG (grayscale or palette); will be quantized to the 4 levels |
| Encoding | Row-major, pixel = 2 bits, **high bit first** (MSB of byte = high bit of pixel value); 14 bytes/row × 56 rows = **exactly 784 bytes** |
| Polarity | Dark pixels = low values (0 = full ink). Do not invert |
| Naming | Registered in `resources/sprite_output/icons/icons_catalog.json` (id, address, name) |

Design guidance: preview both the grayscale render and a dithered 1bpp render (monochrome LCD view) before injecting.

---

## 2. Injection methods

### Method A — Replace an existing icon in place (safest)
1. Encode new image → 784 bytes (2bpp, 56×56).
2. Overwrite the icon cell at its existing address (`icons_catalog.json` → `address` − `0xF80000` = file offset).
3. No directory changes needed — pointer, geometry and cell size unchanged.
4. Re-extract icons from the modified bin and verify the new icon round-trips correctly.

Used for: replacing any of the 75 existing icons (e.g. car symbols, warning lights).

### Method B — Add a new icon
Requires three things, in order:
1. **Free flash space** for one 784-byte cell. Candidate erased regions (verify no references before use):
   - `0xFDFC00–0xFF0000` (~66 KB erased, large)
   - `0xFBA000–0xFBB000` (~7 KB erased)
   - ~2 cells free at `0xF99920–0xF9A200` (before dense code data)
2. **A free directory record.** The main table (22-byte records) starts at file `0x79C82` (addr `0xFF7C82`); more record types follow it — extending the table needs care (see §5).
3. **Wire the record**: fields `[width=56][height=56][bpr=14][bpp=2][icon_ptr24 LE][00×7][next32]` and link it into the chain.

### Method C — Full firmware rebuild
1. Modify the flat bin (methods A/B).
2. Re-encode to Intel Hex `.0pa`: preserve segment structure (`0xF80000`, `0xF90000`, `0xFA0000`, `0xFB0000`…), recompute record checksums (extend `tools/ihex.py` with a writer).
3. Verify: re-parse the new `.0pa` and diff against the modified bin — must be byte-identical.

---

## 3. Flashing constraints (critical)

- The bootloader (`0xFFC000–0xFFFFFF`, not in `.0pa`) performs **RSA signature verification** (`NG_SIGNATUR_PRUEFEN`). Any modified image is **rejected via normal OBD flashing**.
- Options, in order of safety:
  1. **Direct UART flash** of the full MCU (`FT232RL` + `kuji16`) or **Xprog** — bypasses the OBD bootloader path.
  2. OBD flash with `nfsx` **while restoring an `M35080` EEPROM backup** afterwards.
  3. Release stage: patch the signature check in the bootloader (requires dumping `0xFFC000–0xFFFFFF` first).
- **Preserve `M35080` EEPROM**: VIN, mileage, `NETTODAT` coding, Program Mode flag. Always take a full backup before any write.

---

## 4. Tooling to build

| Tool | Purpose |
|---|---|
| `tools/encode_icon.py` | PNG → 784-byte 2bpp cell (quantize to 4 levels, pack MSB-first); supports trim/pad-to-56×56 |
| `tools/inject_icon.py` | Write encoded cell into bin at a given address (method A), or allocate free space + add directory record (method B) |
| `tools/ihex.py` writer mode | Re-encode bin → `.0pa` with segments + checksums (method C) |
| Round-trip check | Re-run `tools/extract_icons.py` on the modified bin and visually verify |

---

## 5. Open items / risks

- **Additional sprite record types exist** after the main directory table (different geometry fields, e.g. bpr=9, and a second pointer table with 18-byte stride). More icon sets may be extractable — investigate before adding new icons of non-56×56 sizes.
- Free-space candidates must be checked for references (scan bin for pointers into those ranges) before use.
- Directory chain termination semantics not yet fully understood (last record's `next` field is not a plain offset) — needed before method B.
- Bench verification required after any flash: icon rendering, no new fault entries.
