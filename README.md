# E60-Diesel-Cluster-Reverse

<p align="center">
  <img src="resources/sprite_output/icons/contact_sheet_0.png" width="200" alt="Contact sheet preview: first 25 of 90 extracted cluster icons">
</p>

Reverse-engineering the graphics assets of the BMW E60 KOMBI6 diesel instrument cluster
firmware `9135270S` (Siemens VDO, Fujitsu MB90F395HA) — extracting icons, fonts, sprites,
and strings to PNG + catalogs, with the end goal of injecting custom assets back into the
firmware image.

## Overview

This project parses the cluster's firmware (Intel Hex `.0pa`), locates and decodes its
bitmap assets, and catalogs them for reuse. All major graphics assets are already
extracted; current work focuses on font mapping resolution and the icon injector.

## Firmware & hardware

| Item | Value |
|------|-------|
| Firmware | `resources/9135270S.0pa` (Intel Hex) |
| MCU | Fujitsu MB90F395HA (Siemens VDO KOMBI6) |
| Parsed binary | `resources/9135270S.bin` — 507,888 bytes |
| Image base | `0xF80000` — file offset = address − `0xF80000` |

## Solved assets (at a glance)

| Asset | Count | Format | Firmware address | Details |
|-------|-------|--------|------------------|---------|
| Main icons | 90 | 56×56 px, 2bpp, 784 B/cell | `0xF88330`–`0xF99610` | [FINDINGS.md](docs/FINDINGS.md) |
| Secondary sprites | 19 | 2bpp, varied sizes, opposite polarity | from `0xF99920` | [FINDINGS.md](docs/FINDINGS.md) |
| Glyph arrays A–F | 6 arrays | 2bpp anti-aliased, proportional | `0xF83964`–`0xF88070` | [FINDINGS.md](docs/FINDINGS.md) |
| — incl. complete 22 px font | B+C | digits + letters + symbols | `0xF83D7A`–`0xF84730` | [EXTRACTED_ASSETS.md](docs/EXTRACTED_ASSETS.md) |
| — incl. large 20 px display font | E | digits + letters S R P N M D C | `0xF8552C`–`0xF861FC` | [EXTRACTED_ASSETS.md](docs/EXTRACTED_ASSETS.md) |
| Small bitmap fonts | 2 | 8×8 px, 1bpp, fixed cells | `0xF833B4`, `0xF836AC` | [FINDINGS.md](docs/FINDINGS.md) |
| String table | 181 strings | null-terminated ASCII (DE/EN) | `0xFF9374`–`0xFF97D0` | [EXTRACTED_ASSETS.md](docs/EXTRACTED_ASSETS.md) |

Full per-asset lookup (IDs, names, PNG paths): [docs/EXTRACTED_ASSETS.md](docs/EXTRACTED_ASSETS.md).

## Repository layout

```
├── tools/                  Python extraction + analysis scripts
│   ├── ihex.py                   .0pa Intel Hex → flat binary
│   ├── extract_icons.py          90 main icons
│   ├── extract_secondary_sprites.py  19 secondary sprites
│   ├── extract_glyph_arrays.py   glyph arrays A–F
│   ├── extract_sprites.py        small 8×8 fonts
│   ├── extract_strings.py        string table catalog
│   └── render_*.py, glyph_sheet.py, scan_regions.py  analysis helpers
├── docs/
│   ├── FINDINGS.md               technical findings: formats, addresses, memory map
│   ├── EXTRACTED_ASSETS.md       reference catalog of all extracted assets
│   ├── ICON_INJECTION_PLAN.md    plan + image requirements for icon injection
│   ├── STATUS_DEC19.md           latest session checkpoint
│   └── DEC_18_STATUS.md          previous project status
└── resources/
    ├── 9135270S.0pa              original firmware (Intel Hex)
    ├── 9135270S.bin              parsed flat binary (base 0xF80000)
    └── sprite_output/            all extracted PNGs + JSON catalogs
```

## Quickstart

```bash
# 1. Parse the .0pa into a flat binary (only if resources/9135270S.bin is missing)
.venv/bin/python tools/ihex.py resources/9135270S.0pa resources/9135270S.bin

# 2. Run an extractor — pass the bin path explicitly (defaults are stale)
.venv/bin/python tools/extract_icons.py resources/9135270S.bin

# 3. Browse results in resources/sprite_output/
#    (icons/individual/*.png, icons_catalog.json, contact sheets, ...)
```

All extractors accept the bin path as the first argument; outputs land in
`resources/sprite_output/`.

## Documentation

- [docs/FINDINGS.md](docs/FINDINGS.md) — technical deep-dive: sprite directory record
  layouts, glyph array formats, char→font mapping table, memory-map corrections
- [docs/EXTRACTED_ASSETS.md](docs/EXTRACTED_ASSETS.md) — asset catalog: every icon,
  sprite, glyph, and string with its firmware address and PNG path
- [docs/ICON_INJECTION_PLAN.md](docs/ICON_INJECTION_PLAN.md) — injection plan and image
  requirements for replacing icons in-place
- [docs/STATUS_DEC19.md](docs/STATUS_DEC19.md) — latest checkpoint / open items

## Open items

1. Resolve char→font mapping table ref→glyph indexing (`0xF832B0`)
2. Identify array F unit format (704–1152 byte units)
3. Implement the icon injector (method A: in-place replace) per
   [docs/ICON_INJECTION_PLAN.md](docs/ICON_INJECTION_PLAN.md)
4. Update `docs/EXTRACTED_ASSETS.md` paths after the resource reorganization
