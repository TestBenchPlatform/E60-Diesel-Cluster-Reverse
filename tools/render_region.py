"""Render a raw region of the firmware image as a 1bpp PNG for visual inspection.

Usage:
    python3 tools/render_region.py <bin> <offset> <length> <width_bits> <out.png> [--lsb] [--scale N] [--invert]
"""
import sys
from PIL import Image

BASE = 0xF80000


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    bin_path, offset, length, width_bits, out = args[0], int(args[1], 0), int(args[2], 0), int(args[3], 0), args[4]
    lsb = "--lsb" in flags
    scale = 4
    for a in sys.argv[1:]:
        if a.startswith("--scale"):
            scale = int(a.split("=")[1]) if "=" in a else 4
    invert = "--invert" in flags

    with open(bin_path, "rb") as f:
        img = f.read()
    data = img[offset:offset + length]

    row_bytes = (width_bits + 7) // 8
    rows = len(data) // row_bytes
    pixels = Image.new("1", (row_bytes * 8, rows), 1 if not invert else 0)
    px = pixels.load()
    for r in range(rows):
        for byte_i in range(row_bytes):
            b = data[r * row_bytes + byte_i]
            for bit in range(8):
                if lsb:
                    set_bit = (b >> bit) & 1
                else:
                    set_bit = (b >> (7 - bit)) & 1
                x = byte_i * 8 + bit
                # in mode "1", 1 = white; firmware sprite bits are usually 1 = lit pixel
                value = 0 if (set_bit and not invert) or (not set_bit and invert) else 1
                px[x, r] = value
    if scale != 1:
        pixels = pixels.resize((pixels.width * scale, pixels.height * scale), Image.NEAREST)
    pixels.save(out)
    print(f"{out}: {pixels.width}x{pixels.height} (region 0x{offset:X}-0x{offset + length:X}, "
          f"addr 0x{BASE + offset:06X}-0x{BASE + offset + length:06X}, {width_bits}px rows, {rows} rows)")


if __name__ == "__main__":
    main()
