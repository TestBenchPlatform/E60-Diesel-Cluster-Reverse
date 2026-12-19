"""Extract sprites/graphics from the 9135270S firmware image into PNGs.

Confirmed layouts (firmware 9135270S.0pa, image base 0xF80000):

1. Font #1 (8x8 ASCII font), offset 0x33B4 (addr 0xF833B4)
   - Fixed 8-byte cells: 8 rows x 8 px, row-major, MSB = leftmost pixel
   - ASCII ordered, glyph for char c at 0x33B4 + (c - 0x20) * 8
   - Covers 0x20 (space) .. 0x7E (~), 95 glyphs

2. Font #2 (variable-height glyphs), offset 0x36AC (addr 0xF836AC) - 0x38CC
   - Glyphs separated by all-zero rows, 8 px wide, row-major
   - Contains uppercase letters, digits, symbols and some tall icon glyphs
   - Character mapping not yet determined -> exported as glyph_NNN.png

3. Periodic record tables (NOT bitmaps, exported as visual reference only)
   - 8-byte entries: [v, v, w, 00, x, y, F8, 00]
   - Regions: 0x38CC, 0x3CB2, 0x4772, 0x4F2C, 0x62D8

Usage:
    python3 tools/extract_sprites.py [resources/sprite_output/9135270S.bin]
"""
import os
import sys

from PIL import Image, ImageDraw

BASE = 0xF80000

# --- confirmed layout constants ---
FONT1_OFF = 0x33B4
FONT1_FIRST_CHAR = 0x20
FONT1_LAST_CHAR = 0x7E
FONT1_CELL = 8  # bytes per glyph (8 rows x 8 px)

FONT2_OFF = 0x36AC
FONT2_END = 0x38CC

PERIODIC_REGIONS = [0x38CC, 0x3CB2, 0x4772, 0x4F2C, 0x62D8]
PERIODIC_LEN = {0x38CC: 152, 0x3CB2: 200, 0x4772: 160, 0x4F2C: 192, 0x62D8: 88}

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "resources", "sprite_output", "sprites")


def char_name(c):
    # filesystem-safe names; avoid / \ and other special chars
    safe = {0x20: "space", 0x21: "exclam", 0x22: "quotedbl", 0x23: "numbersign",
            0x24: "dollar", 0x25: "percent", 0x26: "ampersand", 0x27: "apostrophe",
            0x28: "parenleft", 0x29: "parenright", 0x2A: "asterisk", 0x2B: "plus",
            0x2C: "comma", 0x2D: "hyphen", 0x2E: "period", 0x2F: "slash",
            0x3A: "colon", 0x3B: "semicolon", 0x3C: "less", 0x3D: "equal",
            0x3E: "greater", 0x3F: "question", 0x40: "at", 0x5B: "bracketleft",
            0x5C: "backslash", 0x5D: "bracketright", 0x5E: "asciicircum",
            0x5F: "underscore", 0x60: "grave", 0x7B: "braceleft", 0x7C: "bar",
            0x7D: "braceright", 0x7E: "asciitilde"}
    if c in safe:
        return safe[c]
    if 0x30 <= c <= 0x39:
        return f"digit{chr(c)}"
    if 0x41 <= c <= 0x5A:
        return f"upper{chr(c)}"
    if 0x61 <= c <= 0x7A:
        return f"lower{chr(c)}"
    return f"char_{c:02X}"


def rows_to_image(rows, width_px=8):
    """rows: list of bytes (one per row). Returns 1bpp PIL image (black on white)."""
    row_bytes = (width_px + 7) // 8
    im = Image.new("1", (row_bytes * 8, len(rows)), 1)
    px = im.load()
    for r, row in enumerate(rows):
        row_bytes_list = list(row) if isinstance(row, (bytes, bytearray, list)) else [row]
        for bi in range(row_bytes):
            b = row_bytes_list[bi] if bi < len(row_bytes_list) else 0
            for bit in range(8):
                if (b >> (7 - bit)) & 1:
                    px[bi * 8 + bit, r] = 0
    return im


def extract_font1(img, out_dir):
    d = os.path.join(out_dir, "font1_8x8")
    os.makedirs(d, exist_ok=True)
    glyphs = []
    for c in range(FONT1_FIRST_CHAR, FONT1_LAST_CHAR + 1):
        off = FONT1_OFF + (c - FONT1_FIRST_CHAR) * FONT1_CELL
        rows = [img[off + i] for i in range(FONT1_CELL)]
        im = rows_to_image(rows)
        name = char_name(c)
        im.save(os.path.join(d, f"{name}.png"))
        glyphs.append((c, im))

    # atlas: 16 columns, each cell 8x8 with 1px padding, labeled
    scale = 4
    cols = 16
    cell = 8 * scale + 6
    n_rows = (len(glyphs) + cols - 1) // cols
    atlas = Image.new("RGB", (cols * cell, n_rows * (cell + 10)), "white")
    draw = ImageDraw.Draw(atlas)
    for i, (c, im) in enumerate(glyphs):
        gx, gy = (i % cols) * cell, (i // cols) * (cell + 10)
        big = im.resize((8 * scale, 8 * scale), Image.NEAREST).convert("RGB")
        atlas.paste(big, (gx + 3, gy + 12))
        draw.text((gx + 3, gy), f"{chr(c) if c > 0x20 else 'sp'}", fill="black")
    atlas.save(os.path.join(out_dir, "font1_8x8_atlas.png"))
    print(f"font1: {len(glyphs)} glyphs -> {d}/ + atlas")


def segment_glyphs(data):
    """Split byte stream into glyphs at all-zero rows. Returns [(start_row, [bytes])]."""
    glyphs = []
    current = []
    start = 0
    for i, b in enumerate(data):
        if b == 0:
            if current:
                glyphs.append((start, current))
                current = []
            start = i + 1
        else:
            if not current:
                start = i
            current.append(b)
    if current:
        glyphs.append((start, current))
    return glyphs


def extract_font2(img, out_dir):
    """Font #2: fixed 8-byte cells (8x8 1bpp), 68 glyphs, mixed letters/symbols.
    Same cell format as font #1 but different character coverage."""
    d = os.path.join(out_dir, "font2_8x8")
    os.makedirs(d, exist_ok=True)
    data = img[FONT2_OFF:FONT2_END]
    n = len(data) // 8
    scale = 4
    for i in range(n):
        rows = [data[i * 8 + r] for r in range(8)]
        im = rows_to_image(rows)
        big = im.resize((8 * scale, 8 * scale), Image.NEAREST)
        big.save(os.path.join(d, f"glyph_{i:03d}.png"))

    # atlas
    cols = 10
    cell_w = 8 * scale + 8
    cell_h = 8 * scale + 16
    n_rows = (n + cols - 1) // cols
    atlas = Image.new("RGB", (cols * cell_w, n_rows * cell_h), "white")
    draw = ImageDraw.Draw(atlas)
    for i in range(n):
        rows = [data[i * 8 + r] for r in range(8)]
        im = rows_to_image(rows)
        gx, gy = (i % cols) * cell_w, (i // cols) * cell_h
        big = im.resize((8 * scale, 8 * scale), Image.NEAREST).convert("RGB")
        atlas.paste(big, (gx + 4, gy + 14))
        draw.text((gx + 4, gy + 2), str(i), fill="black")
    atlas.save(os.path.join(out_dir, "font2_atlas.png"))
    print(f"font2: {n} glyphs (fixed 8x8 cells) -> {d}/ + atlas")


def extract_periodic(img, out_dir):
    """Visual reference grids of the unidentified periodic record tables."""
    d = os.path.join(out_dir, "periodic_tables")
    os.makedirs(d, exist_ok=True)
    scale = 6
    for region_off in PERIODIC_REGIONS:
        length = PERIODIC_LEN[region_off]
        data = img[region_off:region_off + length]
        n_entries = len(data) // 8
        cols = 10
        cell = 8 * scale + 6
        n_rows = (n_entries + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cell, n_rows * (cell + 10)), "white")
        draw = ImageDraw.Draw(sheet)
        for i in range(n_entries):
            entry = data[i * 8:(i + 1) * 8]
            im = rows_to_image(list(entry))
            big = im.resize((8 * scale, 8 * scale), Image.NEAREST).convert("RGB")
            gx, gy = (i % cols) * cell, (i // cols) * (cell + 10)
            sheet.paste(big, (gx + 3, gy + 12))
            draw.text((gx + 3, gy), str(i), fill="black")
        sheet.save(os.path.join(d, f"table_0x{region_off:X}.png"))
    print(f"periodic: {len(PERIODIC_REGIONS)} table grids -> {d}/")


def extract_region_overview(img, out_dir):
    """Raw visual overview of the whole graphics area (0x3000-0x5000), 8px rows."""
    d = os.path.join(out_dir, "overviews")
    os.makedirs(d, exist_ok=True)
    start, end = 0x3000, 0x5000
    data = img[start:end]
    # chunk into 512-row strips, 4 strips side by side per sheet
    strip = 512
    n_strips = (len(data) + strip - 1) // strip
    scale = 2
    for s in range(0, n_strips, 4):
        group = list(range(s, min(s + 4, n_strips)))
        cw, ch = 8 * scale, strip * scale
        sheet = Image.new("RGB", (len(group) * (cw + 8), ch + 14), "gray")
        draw = ImageDraw.Draw(sheet)
        for j, si in enumerate(group):
            chunk = data[si * strip:(si + 1) * strip]
            im = rows_to_image(list(chunk))
            big = im.resize((cw, ch), Image.NEAREST).convert("RGB")
            sheet.paste(big, (j * (cw + 8), 14))
            draw.text((j * (cw + 8) + 2, 2), f"0x{start + si * strip:X}", fill="white")
        sheet.save(os.path.join(d, f"overview_0x{start + s * strip:X}.png"))
    print(f"overviews: graphics area 0x{start:X}-0x{end:X} -> {d}/")


def main():
    bin_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(__file__), "..", "resources", "sprite_output", "9135270S.bin")
    img = open(bin_path, "rb").read()
    os.makedirs(OUT_DIR, exist_ok=True)
    extract_font1(img, OUT_DIR)
    extract_font2(img, OUT_DIR)
    extract_periodic(img, OUT_DIR)
    extract_region_overview(img, OUT_DIR)
    print(f"done -> {os.path.abspath(OUT_DIR)}")


if __name__ == "__main__":
    main()
