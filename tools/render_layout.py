"""Render a firmware region with configurable bitmap layout for format discovery.

Usage:
    python3 tools/render_layout.py <bin> <offset> <length> <out_prefix>
Produces several PNG interpretations to identify the correct glyph layout.
"""
import sys
from PIL import Image


def render_rows(data, width_px, path, scale=4, lsb=False):
    """Row-major: each row is width_px bits."""
    row_bytes = (width_px + 7) // 8
    rows = len(data) // row_bytes
    im = Image.new("1", (row_bytes * 8, rows), 1)
    px = im.load()
    for r in range(rows):
        for bi in range(row_bytes):
            b = data[r * row_bytes + bi]
            for bit in range(8):
                set_bit = (b >> (bit if lsb else 7 - bit)) & 1
                px[bi * 8 + bit, r] = 0 if set_bit else 1
    im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(path)
    return im


def render_cols(data, col_bytes, path, scale=4, lsb=False, word_be=True):
    """Column-major: each column is col_bytes bytes (vertical strip)."""
    height = col_bytes * 8
    ncols = len(data) // col_bytes
    im = Image.new("1", (ncols, height), 1)
    px = im.load()
    for c in range(ncols):
        for bi in range(col_bytes):
            b = data[c * col_bytes + bi]
            for bit in range(8):
                set_bit = (b >> (bit if lsb else 7 - bit)) & 1
                y = bi * 8 + bit if word_be else (col_bytes - 1 - bi) * 8 + bit
                px[c, y] = 0 if set_bit else 1
    im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(path)
    return im


def main():
    bin_path, offset, length, prefix = sys.argv[1], int(sys.argv[2], 0), int(sys.argv[3], 0), sys.argv[4]
    data = open(bin_path, "rb").read()[offset:offset + length]

    render_rows(data, 8, f"{prefix}_row8.png", scale=6)
    render_rows(data, 16, f"{prefix}_row16.png", scale=4)
    render_cols(data, 1, f"{prefix}_col1.png", scale=6)
    render_cols(data, 2, f"{prefix}_col2.png", scale=4)
    render_cols(data, 2, f"{prefix}_col2le.png", scale=4, word_be=False)
    print("rendered:", prefix)


if __name__ == "__main__":
    main()
