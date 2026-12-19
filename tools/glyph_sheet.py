"""Segment a region into glyphs (split on blank rows) and render a labeled contact sheet.

Usage:
    python3 tools/glyph_sheet.py <bin> <offset> <length> <out.png> [--width 8] [--gap 2]
"""
import sys
from PIL import Image, ImageDraw


def segment(data, width_px=8, min_rows=1):
    """Split byte stream into glyphs at runs of >=1 all-zero rows."""
    row_bytes = (width_px + 7) // 8
    rows = [data[i:i + row_bytes] for i in range(0, len(data) - row_bytes + 1, row_bytes)]
    glyphs = []
    current = []
    start = 0
    for i, row in enumerate(rows):
        if all(b == 0 for b in row):
            if current:
                glyphs.append((start, current))
                current = []
            start = i + 1
        else:
            if not current:
                start = i
            current.append(row)
    if current:
        glyphs.append((start, current))
    return glyphs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    bin_path, offset, length, out = args[0], int(args[1], 0), int(args[2], 0), args[3]
    width_px = 8
    for a in sys.argv[1:]:
        if a.startswith("--width"):
            width_px = int(a.split("=")[1]) if "=" in a else 8

    data = open(bin_path, "rb").read()[offset:offset + length]
    glyphs = segment(data, width_px)
    print(f"{len(glyphs)} glyph candidates")

    # pack into grid: each cell 8*scale wide, variable height, max 10 rows tall normalized
    scale = 4
    cell_w = width_px * scale + 8
    cell_h = 12 * scale + 16
    cols = 8
    n_rows = (len(glyphs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell_w, n_rows * cell_h), "white")
    draw = ImageDraw.Draw(sheet)

    for idx, (start_row, rows) in enumerate(glyphs):
        gx = (idx % cols) * cell_w
        gy = (idx // cols) * cell_h
        h = len(rows)
        im = Image.new("1", (width_px, h), 1)
        px = im.load()
        for r, row in enumerate(rows):
            for bit in range(8):
                if (row[bit // 8] >> (7 - bit % 8)) & 1:
                    px[bit, r] = 0
        im = im.resize((width_px * scale, h * scale), Image.NEAREST)
        sheet.paste(im, (gx + 4, gy + 14))
        draw.text((gx + 4, gy + 2), f"{idx} r{start_row} h{h}", fill="black")
    sheet.save(out)
    print(f"saved {out} ({sheet.width}x{sheet.height})")


if __name__ == "__main__":
    main()
