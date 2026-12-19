# Extracted Firmware Assets — Reference Catalog

Reference catalog of all assets extracted from the BMW E60 KOMBI6 cluster firmware
`9135270S.0pa` and stored under `resources/sprite_output/`.
Audience: project contributors. Purpose: quickly find which extracted file holds
which icon, glyph, sprite, or string, and at which firmware address it originates.

## 1. Overview

- **Source firmware:** `resources/9135270S.0pa` (Siemens VDO KOMBI6, Fujitsu MB90F395HA).
- **Parsed binary:** `resources/sprite_output/9135270S.bin` — 507,888 bytes, image base `0xF80000`.
- **Address convention:** all firmware addresses below are absolute (base `0xF80000`).
  File offset inside the `.bin` = address − `0xF80000`.
- **Extraction tools:** scripts in `tools/` (`ihex.py`, `extract_icons.py`,
  `extract_secondary_sprites.py`, `extract_glyph_arrays.py`, `extract_sprites.py`,
  `extract_strings.py`). Re-run them to regenerate all PNGs and catalogs.
- **Caveat:** asset *names* are visual identifications made during extraction;
  they may not match BMW's internal names. Addresses and file paths are exact.

## 2. Quick lookup: icons (90 sprites, 56×56 px, 2bpp)

All PNGs are in `resources/sprite_output/icons/individual/` (full cell + trimmed version
per icon). Contact sheets: `resources/sprite_output/icons/contact_sheet_*.png`.
Full machine-readable catalog: `resources/sprite_output/icons/icons_catalog.json`.

| ID | Name | Firmware address | PNG file |
|----|------|------------------|----------|
| 0 | SERVICE_car | `0xf88330` | `icon_000_0xF88330_56x56_2bpp.png` |
| 1 | hood_open_gears | `0xf88640` | `icon_001_0xF88640_56x56_2bpp.png` |
| 2 | paragraph_car | `0xf88950` | `icon_002_0xF88950_56x56_2bpp.png` |
| 3 | glow_plug | `0xf88c60` | `icon_003_0xF88C60_56x56_2bpp.png` |
| 4 | gear_cog_dotted | `0xf88f70` | `icon_004_0xF88F70_56x56_2bpp.png` |
| 5 | DIESEL_grille | `0xf89280` | `icon_005_0xF89280_56x56_2bpp.png` |
| 6 | warning_circle_hood | `0xf89590` | `icon_006_0xF89590_56x56_2bpp.png` |
| 7 | fan_grille | `0xf898a0` | `icon_007_0xF898A0_56x56_2bpp.png` |
| 8 | fuel_gauge_circle | `0xf89bb0` | `icon_008_0xF89BB0_56x56_2bpp.png` |
| 9 | warning_circle_hood2 | `0xf89ec0` | `icon_009_0xF89EC0_56x56_2bpp.png` |
| 10 | PARK_P_circle | `0xf8a1d0` | `icon_010_0xF8A1D0_56x56_2bpp.png` |
| 11 | gear_lever_RND | `0xf8a4e0` | `icon_011_0xF8A4E0_56x56_2bpp.png` |
| 12 | cars_congestion_warning | `0xf8a7f0` | `icon_012_0xF8A7F0_56x56_2bpp.png` |
| 13 | menu_A_auto | `0xf8ab00` | `icon_013_0xF8AB00_56x56_2bpp.png` |
| 14 | ABS_4x4_text | `0xf8ae10` | `icon_014_0xF8AE10_56x56_2bpp.png` |
| 15 | weather_visibility_warning | `0xf8b120` | `icon_015_0xF8B120_56x56_2bpp.png` |
| 16 | DTC_text | `0xf8b430` | `icon_016_0xF8B430_56x56_2bpp.png` |
| 17 | gauge_needle | `0xf8b740` | `icon_017_0xF8B740_56x56_2bpp.png` |
| 18 | 4x4_warning | `0xf8ba50` | `icon_018_0xF8BA50_56x56_2bpp.png` |
| 19 | R_down_arrow | `0xf8bd60` | `icon_019_0xF8BD60_56x56_2bpp.png` |
| 20 | R_up_arrow_plus | `0xf8c070` | `icon_020_0xF8C070_56x56_2bpp.png` |
| 21 | gear_selector_PRND | `0xf8c380` | `icon_021_0xF8C380_56x56_2bpp.png` |
| 22 | gear_P_park | `0xf8c690` | `icon_022_0xF8C690_56x56_2bpp.png` |
| 23 | warning_triangle_4x4 | `0xf8c9a0` | `icon_023_0xF8C9A0_56x56_2bpp.png` |
| 24 | CAR_side_waves | `0xf8ccb0` | `icon_024_0xF8CCB0_56x56_2bpp.png` |
| 25 | START_car_arrow | `0xf8cfc0` | `icon_025_0xF8CFC0_56x56_2bpp.png` |
| 26 | CAR_front_arrow | `0xf8d2d0` | `icon_026_0xF8D2D0_56x56_2bpp.png` |
| 27 | LIMIT_oval | `0xf8d5e0` | `icon_027_0xF8D5E0_56x56_2bpp.png` |
| 28 | SOS_crossed | `0xf8d8f0` | `icon_028_0xF8D8F0_56x56_2bpp.png` |
| 29 | CAR_side_sedan | `0xf8dc00` | `icon_029_0xF8DC00_56x56_2bpp.png` |
| 30 | exclamation_mark | `0xf8df10` | `icon_030_0xF8DF10_56x56_2bpp.png` |
| 31 | CAR_side_lr_arrows | `0xf8e220` | `icon_031_0xF8E220_56x56_2bpp.png` |
| 32 | immobilizer_key_lock | `0xf8e530` | `icon_032_0xF8E530_56x56_2bpp.png` |
| 33 | bowl_steam_warning | `0xf8e840` | `icon_033_0xF8E840_56x56_2bpp.png` |
| 34 | warning_gauge_composite | `0xf8eb50` | `icon_034_0xF8EB50_56x56_2bpp.png` |
| 35 | CAR_side_sedan2 | `0xf8ee60` | `icon_035_0xF8EE60_56x56_2bpp.png` |
| 36 | SERVICE_car2 | `0xf8f170` | `icon_036_0xF8F170_56x56_2bpp.png` |
| 37 | headlight_beam | `0xf8f480` | `icon_037_0xF8F480_56x56_2bpp.png` |
| 38 | battery_acid_warning | `0xf8f790` | `icon_038_0xF8F790_56x56_2bpp.png` |
| 39 | exclamation_road | `0xf8faa0` | `icon_039_0xF8FAA0_56x56_2bpp.png` |
| 40 | warning_triangle_circle_arrow | `0xf90000` | `icon_040_0xF90000_56x56_2bpp.png` |
| 41 | exclamation_circle_rays_1 | `0xf90310` | `icon_041_0xF90310_56x56_2bpp.png` |
| 42 | padlock_circle | `0xf90620` | `icon_042_0xF90620_56x56_2bpp.png` |
| 43 | wireless_antenna_battery | `0xf90930` | `icon_043_0xF90930_56x56_2bpp.png` |
| 44 | crossed_tools | `0xf90c40` | `icon_044_0xF90C40_56x56_2bpp.png` |
| 45 | battery_key | `0xf90f50` | `icon_045_0xF90F50_56x56_2bpp.png` |
| 46 | CAR_rear_cloud | `0xf91260` | `icon_046_0xF91260_56x56_2bpp.png` |
| 47 | CAR_side_exclamation | `0xf91570` | `icon_047_0xF91570_56x56_2bpp.png` |
| 48 | clock_odometer_digits | `0xf91880` | `icon_048_0xF91880_56x56_2bpp.png` |
| 49 | CAR_on_lift | `0xf91b90` | `icon_049_0xF91B90_56x56_2bpp.png` |
| 50 | P_signal_triangle_warning | `0xf91ea0` | `icon_050_0xF91EA0_56x56_2bpp.png` |
| 51 | bowl_exclamation | `0xf921b0` | `icon_051_0xF921B0_56x56_2bpp.png` |
| 52 | exclamation_circle_lines | `0xf924c0` | `icon_052_0xF924C0_56x56_2bpp.png` |
| 53 | goggles_lines | `0xf927d0` | `icon_053_0xF927D0_56x56_2bpp.png` |
| 54 | lines_exclamation_oval | `0xf92ae0` | `icon_054_0xF92AE0_56x56_2bpp.png` |
| 55 | lines_exclamation_oval2 | `0xf92df0` | `icon_055_0xF92DF0_56x56_2bpp.png` |
| 56 | eye_oval_exclamation | `0xf93100` | `icon_056_0xF93100_56x56_2bpp.png` |
| 57 | warning_triangle_exclamation | `0xf93410` | `icon_057_0xF93410_56x56_2bpp.png` |
| 58 | key_horizontal | `0xf93720` | `icon_058_0xF93720_56x56_2bpp.png` |
| 59 | exclamation_circle_rays2 | `0xf93a30` | `icon_059_0xF93A30_56x56_2bpp.png` |
| 60 | CAR_top_left_arrow | `0xf93d40` | `icon_060_0xF93D40_56x56_2bpp.png` |
| 61 | CAR_top_right_arrow | `0xf94050` | `icon_061_0xF94050_56x56_2bpp.png` |
| 62 | CAR_top_left_arrow2 | `0xf94360` | `icon_062_0xF94360_56x56_2bpp.png` |
| 63 | CAR_top_right_arrow2 | `0xf94670` | `icon_063_0xF94670_56x56_2bpp.png` |
| 64 | CAR_side_profile | `0xf94980` | `icon_064_0xF94980_56x56_2bpp.png` |
| 65 | CAR_side_sport | `0xf94c90` | `icon_065_0xF94C90_56x56_2bpp.png` |
| 66 | bowl_liquid_spill | `0xf94fa0` | `icon_066_0xF94FA0_56x56_2bpp.png` |
| 67 | battery_plus_minus | `0xf952b0` | `icon_067_0xF952B0_56x56_2bpp.png` |
| 68 | fuel_pump_nozzle | `0xf955c0` | `icon_068_0xF955C0_56x56_2bpp.png` |
| 69 | gear_exclamation | `0xf958d0` | `icon_069_0xF958D0_56x56_2bpp.png` |
| 70 | CHECK_OK_text | `0xf95be0` | `icon_070_0xF95BE0_56x56_2bpp.png` |
| 71 | warning_triangle_gear | `0xf95ef0` | `icon_071_0xF95EF0_56x56_2bpp.png` |
| 72 | oil_can_drop | `0xf96200` | `icon_072_0xF96200_56x56_2bpp.png` |
| 73 | goggles | `0xf96510` | `icon_073_0xF96510_56x56_2bpp.png` |
| 74 | coolant_tank_waves | `0xf96820` | `icon_074_0xF96820_56x56_2bpp.png` |
| 75 | thermometer_water | `0xf96b30` | `icon_075_0xF96B30_56x56_2bpp.png` |
| 76 | oil_can_waves_drop | `0xf96e40` | `icon_076_0xF96E40_56x56_2bpp.png` |
| 77 | oil_can_variant | `0xf97150` | `icon_077_0xF97150_56x56_2bpp.png` |
| 78 | ABS_circle | `0xf97460` | `icon_078_0xF97460_56x56_2bpp.png` |
| 79 | exclamation_circle_brackets | `0xf97770` | `icon_079_0xF97770_56x56_2bpp.png` |
| 80 | tire_pressure_warning | `0xf97a80` | `icon_080_0xF97A80_56x56_2bpp.png` |
| 81 | CAR_side_suspension_arrows | `0xf97d90` | `icon_081_0xF97D90_56x56_2bpp.png` |
| 82 | gauge_exclamation | `0xf980a0` | `icon_082_0xF980A0_56x56_2bpp.png` |
| 83 | CAR_front_gauge_exclamation | `0xf983b0` | `icon_083_0xF983B0_56x56_2bpp.png` |
| 84 | dipstick_exclamation | `0xf986c0` | `icon_084_0xF986C0_56x56_2bpp.png` |
| 85 | CAR_front_arrows_exclamation | `0xf989d0` | `icon_085_0xF989D0_56x56_2bpp.png` |
| 86 | warning_triangle_circle_exclamation | `0xf98ce0` | `icon_086_0xF98CE0_56x56_2bpp.png` |
| 87 | engine_outline | `0xf98ff0` | `icon_087_0xF98FF0_56x56_2bpp.png` |
| 88 | mechanic_tools_person | `0xf99300` | `icon_088_0xF99300_56x56_2bpp.png` |
| 89 | person_falling_warning | `0xf99610` | `icon_089_0xF99610_56x56_2bpp.png` |

## 3. Quick lookup: secondary sprites (19 display elements)

All PNGs are in `resources/sprite_output/secondary_sprites/individual/`.
Note: these use **opposite polarity** to the main icons (background = 0).
Catalog: `resources/sprite_output/secondary_sprites/catalog.json`.

| ID | Name (visual) | Firmware address | Dimensions | PNG file |
|----|---------------|------------------|------------|----------|
| 0 | menu/gauge/warning composite | `0xf99920` | 34×22 | `sprite_000_0xF99920_34x22.png` |
| 1 | menu/gauge/warning composite (variant) | `0xf999e6` | 21×14 | `sprite_001_0xF999E6_21x14.png` |
| 2 | HDC text | `0xf99a3a` | 21×9 | `sprite_002_0xF99A3A_21x9.png` |
| 3 | diagonal arrow | `0xf99a70` | 23×12 | `sprite_003_0xF99A70_23x12.png` |
| 4 | height-adjust arrows | `0xf99ab8` | 9×44 | `sprite_004_0xF99AB8_9x44.png` |
| 5 | vertical slider | `0xf99b3c` | 5×44 | `sprite_005_0xF99B3C_5x44.png` |
| 6 | SPORT text | `0xf99b94` | 33×9 | `sprite_006_0xF99B94_33x9.png` |
| 7 | 50% dither pattern | `0xf99be5` | 16×16 | `sprite_007_0xF99BE5_16x16.png` |
| 8 | vertical bar with dot | `0xf99c25` | 5×22 | `sprite_008_0xF99C25_5x22.png` |
| 9 | mls text | `0xf99c51` | 18×8 | `sprite_009_0xF99C51_18x8.png` |
| 10 | km text | `0xf99c79` | 16×8 | `sprite_010_0xF99C79_16x8.png` |
| 11 | warning triangle ! (outline) | `0xf99c99` | 56×56 | `sprite_011_0xF99C99_56x56.png` |
| 12 | gauge arc with arrow | `0xf99fa9` | 52×22 | `sprite_012_0xF99FA9_52x22.png` |
| 13 | V = -> fuel pump composite | `0xf9a0c7` | 28×17 | `sprite_013_0xF9A0C7_28x17.png` |
| 14 | fuel pump | `0xf9a13e` | 28×17 | `sprite_014_0xF9A13E_28x17.png` |
| 15 | fuel pump (narrow) | `0xf9a1b5` | 12×17 | `sprite_015_0xF9A1B5_12x17.png` |
| 16 | speedometer gauge | `0xf9a1e8` | 14×17 | `sprite_016_0xF9A1E8_14x17.png` |
| 17 | clock | `0xf9a22c` | 13×17 | `sprite_017_0xF9A22C_13x17.png` |
| 18 | warning triangle ! (filled) | `0xf9a270` | 14×13 | `sprite_018_0xF9A270_14x13.png` |

## 4. Quick lookup: font glyphs

Glyph arrays are 2bpp anti-aliased bitmaps with **proportional widths**.
Each array has a pointer directory (LE32) and per-glyph catalogs.
Contact sheets: `resources/sprite_output/glyph_arrays/array_<X>_sheet.png`.

| Array | Height | Glyphs | Firmware address range | Content |
|-------|--------|--------|------------------------|---------|
| A | 13 px | 19 | `0xF83964`–`0xF83C97` | Small proportional font (partial set) |
| B | 22 px | 15 | `0xF83D7A`–`0xF843AA` | `_ T S R O K E ? ! 9 8 7 6 5 4` |
| C | 22 px | 10 | `0xF84418`–`0xF84730` | `3 2 1 0 / \| - , +` — completes digits 0–9 with B |
| D | 18 px | 13 | `0xF8487E`–`0xF84CFE` | Second font size (digits 9–5+) |
| E | 20 px | 23 | `0xF8552C`–`0xF861FC` | **Large display font**: digits 9–0, letters S R P N M D C, `_ / - =` |
| F | unknown | 10 | `0xF86310`–`0xF87DB0` | 704–1152 byte units; format not yet identified |

Per-glyph catalogs: `resources/sprite_output/glyph_arrays/array_<X>/catalog.json`.
Note: catalog `width` is the storage width (maximum for the row stride); actual ink
may be narrower. Arrays **B + C** together form a complete 22 px font; **E** is the
large 20 px display font.

Small bitmap fonts (8×8, 1bpp, fixed cells) are in `resources/sprite_output/sprites/`:
`font1_8x8/` (95 ASCII glyphs) and `font2_8x8/` (68 symbol glyphs), plus atlas PNGs.

## 5. Quick lookup: strings

The cluster's message/string table lives at firmware **`0xFF9374`–`0xFF97D0`**
(181 null-terminated ASCII strings, including single-character unit symbols).

Full catalogs:
- `resources/sprite_output/strings/strings_catalog.txt` — address + string, readable list
- `resources/sprite_output/strings/strings_catalog.json` — structured (offset, address, length)

Key function-name and label strings:

| Firmware address | String |
|------------------|--------|
| `0xff93cb` | `Ungueltig` |
| `0xff95b4` | `LOCK: ` |
| `0xff95ce` | `NTC1  NTC2` |
| `0xff966c` | `CBS-MODE` |
| `0xff9697` | `UB` |
| `0xff96e7` | `N-MOT-MOM` |
| `0xff96fa` | `ATMP-MOM` |
| `0xff9703` | `KTMP-MOM` |
| `0xff9725` | `TANK L R S` |
| `0xff9730` | `RW-MOM` |
| `0xff9737` | `RW-VERB` |
| `0xff976f` | `VERB-MOM` |
| `0xff97b8` | `BMWTNR` |
| `0xff97bf` | `K-ZAHL W / T` |
| `0xff97cc` | `FGSTNR` |

Note: `SPORT`, `km`, `mls` are **sprites** (section 3), not text strings.

## 6. File inventory

```
resources/sprite_output/
├── 9135270S.bin               Parsed firmware image (base 0xF80000)
├── FINDINGS.md                Technical reverse-engineering findings (formats, addresses)
├── icons/                     90 main icons (56×56 2bpp)
│   ├── individual/            180 PNGs (full cell + trimmed per icon)
│   ├── contact_sheet_*.png    Visual overview sheets
│   └── icons_catalog.json     id, name, address, dimensions, file
├── secondary_sprites/         19 display elements (varied sizes)
│   ├── individual/            19 PNGs
│   ├── contact_sheet_*.png    Visual overview sheets
│   └── catalog.json           id, address, dimensions, file
├── glyph_arrays/              6 proportional font/glyph arrays (A–F)
│   ├── array_A/ … array_F/    Per-glyph PNGs + catalog.json
│   ├── array_*_sheet.png      Contact sheets per array
│   └── catalog_all.json       Combined glyph catalog
├── sprites/                   Small 8×8 bitmap fonts and raw overviews
│   ├── font1_8x8/             95 ASCII glyphs + atlas
│   ├── font2_8x8/             68 symbol glyphs + atlas
│   ├── periodic_tables/       Visual grids of data-table regions
│   └── overviews/             Raw renders of the graphics area
└── strings/                   Message/string table catalogs
    ├── strings_catalog.txt    Address + string list (181 entries)
    └── strings_catalog.json   Structured catalog (+ whole-image scan)
```

## 7. Format quick reference

| Asset | Format |
|-------|--------|
| Main icons | 56×56 px, 2bpp (4 gray levels), row-major, 14 bytes/row = 784 bytes/cell. Gray `0` = ink, `3` = background. Directory: 22-byte records at `0xFF9A96` (10) and `0xFF9C14` (80). |
| Secondary sprites | 2bpp, varied geometries, row-padded stride. Directory: 18-byte records with marker `0xA46E` at `0xFF7A318`. **Opposite polarity** (background = 0). |
| Glyph arrays | 2bpp anti-aliased, proportional widths; glyph size = stride × height, stride = ceil(width×2/8). Pointer directories (LE32) in file `0x3000`–`0x6330`. |
| Small fonts | 8×8 px, 1bpp, fixed 8-byte cells, row-major, MSB = leftmost pixel. |
| String table | Null-terminated printable ASCII at `0xFF9374`–`0xFF97D0`. |

Full technical details: `resources/sprite_output/FINDINGS.md`.
Injection planning: `docs/ICON_INJECTION_PLAN.md`.

## 8. Glossary

| Term | Meaning |
|------|---------|
| **Sprite** | A small bitmap graphic (icon, symbol, label) stored in firmware. |
| **Glyph** | A single character bitmap in a font. |
| **2bpp** | 2 bits per pixel = 4 gray levels (0–3), used for anti-aliased edges. |
| **1bpp** | 1 bit per pixel = pure black/white. |
| **Anti-aliasing** | Gray edge pixels that make curves look smooth on the LCD. |
| **Row-major** | Bitmap stored row by row, left to right. |
| **Flash segment** | A contiguous address block of the MCU flash (e.g. `0xF80000`, `0xF90000`). |
| **Firmware address vs file offset** | Address = absolute in MCU flash; file offset = address − `0xF80000` in the `.bin`. |
| **Directory record** | A table entry pointing to a sprite/glyph, with its geometry. |
| **Contact sheet** | PNG grid showing many extracted assets at once for visual review. |
| **Catalog (JSON)** | Machine-readable index of extracted assets (id, address, dimensions, file). |
