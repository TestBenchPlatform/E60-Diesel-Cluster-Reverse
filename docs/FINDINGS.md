# Firmware 9135270S — Graphics Findings & Sprite Export

Image: `9135270S.bin` (507,888 bytes, base `0xF80000`, parsed from `9135270S.0pa` Intel Hex)
Tools: `tools/ihex.py`, `tools/extract_sprites.py` (fonts), `tools/extract_icons.py` (icon directory)
Output: `resources/sprite_output/`

> **Note:** memory map may contain discrepancies due to a different firmware
> (7842584A). For 9135270S the map differs — see corrections below.

## Icon sprites — SOLVED (90 icons, 56x56 2bpp each)

### Sprite directory
Linked list of 22-byte records, starts at file offset `0x79C82` (addr `0xFF7C82`):

| Offset | Field | Value |
|---|---|---|
| +0 | u16 LE | 56 (icon width in px) |
| +2 | u16 LE | 56 (icon height in px) |
| +4 | u16 LE | 14 (bytes per row = 56px * 2bpp / 8) |
| +6 | u16 LE | 2 (bits per pixel) |
| +8 | u24 LE | icon bitmap absolute address |
| +11 | 7x 00 | reserved |
| +18 | u32 LE | next record (segment-relative) |

### Icon bitmap format
- **56 px x 56 px, 2 bits per pixel (4 gray levels = anti-aliasing)**, row-major
- 14 bytes/row (56 px * 2 bpp / 8) = **784 bytes per icon cell**
- Pixel bit order: high bit first (MSB of byte = high bit of pixel value)
- Gray mapping: `0` = black ink, `1` = dark gray, `2` = light gray, `3` = white background
- Directory fields decode as: width=56, height=56, bytes/row=14, flags=2 (= bpp)
- Icons packed contiguously in 784-byte cells within each flash segment;
  padding at the `0xF8`/0xF9 segment boundary
- **90 icons total**, first at `0xF88330`, last at `0xF99610` (contiguous 784-byte cells)
- Two directory regions: `0xFF9A96` (10 records) + `0xFF9C14` (80 records) —
  possibly one directory per LCD section
- Many icons contain **pre-rendered text** (SERVICE, DIESEL, PARK, DTC, ABS, 4x4, SPORT, km, mls)
- The cluster LCD is monochrome: firmware presumably dithers the 2bpp grays to 1bpp at draw time.
  Rendering as 1bpp directly (old extractor) produced speckled edges — the "bad pixels" issue.

### Extracted icon set (all named in `icons/icons_catalog.json`)
Car icons: `CAR_side_waves`, `CAR_front_arrow`, `CAR_side_sedan`, `CAR_side_lr_arrows`,
`CAR_side_sedan2`, `SERVICE_car`, `CAR_rear_cloud`, `CAR_side_exclamation`, `CAR_on_lift`,
`CAR_top_left/right_arrow` (x2), `CAR_side_profile`, `CAR_side_sport`,
`CAR_side_suspension_arrows`, `CAR_front_gauge_exclamation`, `CAR_front_arrows_exclamation`

Text: `DTC`, `LIMIT`, `SOS_crossed`, `SERVICE`, `START`, `CHECK OK`, `ABS`, `4x4`
Systems: engine outline, oil can (x3), coolant tank, fuel pump, battery (x3), tire pressure,
gear selector P/R/N/D, gear P, immobilizer key+lock, glow plug pre-heat
Warnings: many `!`-in-circle/triangle variants, bowl spill, thermometer, goggles, dipstick

Output: `resources/sprite_output/icons/` — `individual/` (75 full cells + trimmed PNGs),
`contact_sheet_*.png`, `icons_catalog.json` (id, address, name, dimensions).

## Secondary sprite directory — SOLVED (19 sprites, varied geometries)

18-byte records with marker `0xA46E`, at file `0x7A318`+ (addr `0xFF7A318`):

| Offset | Field |
|---|---|
| +0 | u16 LE = width px |
| +2 | u16 LE = height rows |
| +4 | u16 LE = stride bytes (= ceil(width*2/8), row-padded) |
| +6 | u16 LE = bpp = 2 |
| +8 | u24 LE = sprite address |
| +12 | u16 = 0xA46E marker |

- Sprites packed contiguously from `0xF99920`; cell size (stride×height) exactly matches
  pointer deltas for all 19 records (verified)
- **Opposite polarity vs main icons**: background = 0, shape = high values
- Contains: SPORT/km/mls unit labels, gauge/clock icons, fuel pumps, battery,
  warning triangles, 16x16 dither pattern, more 56x56 icons
- -> `resources/sprite_output/secondary_sprites/` (`tools/extract_secondary_sprites.py`)

## String/Message Table (file 0x79374-0x797D0, addr 0xFF9374+)
Cluster's internal message/name labels in German/English, incl. the hidden-menu functions
from DEC_18_STATUS.md: `KTMP-MOM`, `TANK L R S`, `VERB-MOM`, `UB`, `RW-MOM`, `NTC1/NTC2`,
plus `Ungueltig` (invalid), `LOCK:`, `CBS-MODE`, units (km/h, mpg, l/100km, U/min),
identification labels (`TNR`=part number, `FGSTNR`=VIN, `K-ZAHL`=coding, `BMW`).

## Font Descriptor & Glyph Arrays — LARGE FONTS FOUND

### Font descriptor (file 0x797D4, addr 0xFF97D4)
LE32 table: `[code_fn 0xFD7608][code_fn 0xFD75E6][font#1 0xF833B4][font#1 0xF833B4][...]`
followed by FC-segment code pointers. Group headers `[flags 0x0101][ptr->descriptor][32][32]`
precede 8-byte records `[sprite_ptr][id][value]` referencing glyph data.

### Glyph arrays (2bpp anti-aliased, proportional widths) — tools/extract_glyph_arrays.py
Pointer directories (LE32) at file 0x3000-0x6330 point to glyph bitmaps at 0xF83964-0xF88070.
Glyph size = stride × height; stride = ceil(width×2/8).

| Array | Glyph addr range | Height | Content |
|---|---|---|---|
| A | 0xF83964-0xF83C97 | 13px | small proportional font (partial) |
| B | 0xF83D7A-0xF843AA | **22px** | `_ T S R O K E ? ! 9 8 7 6 5 4` |
| C | 0xF84418-0xF84730 | **22px** | `3 2 1 0 / \| - , +` (completes digits 0-9!) |
| D | 0xF8487E-0xF84CFE | **18px** | second font size, digits 9-5+ |
| E | 0xF8552C-0xF861FC | **20px** | **LARGE DISPLAY FONT**: `_ S R P N M D C 9 8 7 6 5 4 3 2 1 0 / - =` |
| F | 0xF86310-0xF88070 | ? | 704-1152 byte units, format unknown (not glyphs at h64) |

Arrays B+C together = complete 22px font (digits 0-9 + letters + symbols).
Array E = 20px large display font (full digits + letters, M widest at 48px).
-> `resources/sprite_output/glyph_arrays/` (per-array catalogs + contact sheets)

### Char→font mapping table (file 0x32B0-0x33B0, addr 0xF832B0)
16-bit LE pairs `(ascii_char, ref)`, `0xFFFF` = not available. Multiple refs per char
(e.g. `A`→`0x5F,0x60,0x61,0x62,0x63`) = one ref per font/size containing the glyph.
Refs 0x5F-0x7D (95-125). Exact ref→glyph resolution still TBD (candidates: index into
global glyph list, or byte offset ×8 from font #1 start).

## Fonts (small 8x8 bitmap fonts)

### Font #1 — 8x8 ASCII font (offset `0x33B4`, addr `0xF833B4`)
- Fixed 8-byte cells: 8 rows x 8 px, row-major, MSB = leftmost pixel
- Glyph for char `c` at `0x33B4 + (c - 0x20) * 8`; covers ASCII `0x20`–`0x7E` (95 glyphs)
- -> `sprites/font1_8x8/` + `font1_8x8_atlas.png`

### Font #2 — fixed 8x8 cells (offset `0x36AC`–`0x38CC`, 68 glyphs)
- Same cell format as font #1: fixed 8-byte cells, 8 rows x 8 px, 1bpp, MSB = leftmost
- 544 bytes = exactly 68 cells; mixed content: letters, digits, currency symbols (€/£/¥),
  arrows, math operators — a symbol/variant font, not plain ASCII
- Bit-pair statistics match font #1 (1bpp profile), **not** the 2bpp icon profile
- Character mapping **not yet determined** -> `sprites/font2_8x8/glyph_NNN.png` + `font2_atlas.png`

### Font review notes
- Both fonts are **1bpp and pixel-crisp**; earlier "rough" look was a segmentation artifact,
  now fixed with fixed-cell extraction
- The **smooth large text** in the cluster reference (speed, odometer, gear) is a **larger
  font, likely 2bpp anti-aliased**, not yet located — candidate hunt pending
- LCD has **2 sections** -> different sections likely use different fonts/sprite geometries,
  consistent with the multiple sprite record types found after the icon directory

### Char->font mapping table (offset ~`0x3200`–`0x33B0`)
- 16-bit LE word pairs `(char, ref)`, `0xFFFF` = no mapping; multiple refs per char
  (likely one per font/size containing the glyph). Semantics TBD.

## Not bitmaps (data tables)

### Periodic 8-byte record tables
Entry layout: `[v, v, w, 00, x, y, F8, 00]` — not glyph data.
Regions: `0x38CC`, `0x3CB2`, `0x4772`, `0x4F2C`, `0x62D8`. Visual grids: `sprites/periodic_tables/`.

## Corrections to DEC_18 memory map (for 9135270S)

| Doc says | Actual |
|---|---|
| Graphics at `0xF8B000–0xF9D5FF` (uncompressed icons 64–88px) | Icons at `0xF8B120`–`0xF99920`, **112x56 fixed cells**, directory at `0xFF7C82` |
| Code at `0xFA0000+` | Dense code-like data from ~`0xF9A200` onwards |
| Fonts in graphics region | Fonts actually at `0xF833B4`+ (F8 segment, low offsets) |

## Next steps
- Identify font #2 character mapping (via mapping table at ~`0x3200`)
- Identify periodic record tables (needs 9135270S decompile; `komb60.c` is for 7842584A)
- Use icon bitmaps as replacement candidates for custom logo/splash sprites
