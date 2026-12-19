"""Extract all glyph arrays from the F8 segment using pointer directories.

Discovery:
- Pointer arrays (LE32) at file 0x3000-0x6330 point to glyph bitmaps at
  0xF83964-0xF88070 (absolute).
- Glyphs are 2bpp anti-aliased, constant height per array (e.g. 22 rows),
  proportional widths (stride = ceil(width*2/8) bytes per row).
- Glyph size = stride * height; consecutive pointer diffs give sizes.

Usage:
    .venv/bin/python tools/extract_glyph_arrays.py [bin]
"""
import json
import os
import sys

from PIL import Image, ImageDraw

BASE = 0xF80000
# file ranges containing pointer directories -> glyph address ranges
ARRAYS = {
    "A": {"dir": (0x38D0, 0x3964), "glyphs": (0xF83964, 0xF83CB2)},
    "B": {"dir": (0x3D06, 0x3D76), "glyphs": (0xF83D7A, 0xF84418)},
    "C": {"dir": (0x3CB6, 0x3CFE), "glyphs": (0xF84418, 0xF84772)},
    "D": {"dir": (0x47A6, 0x480E), "glyphs": (0xF8487E, 0xF84F2C)},
    "E": {"dir": (0x4F38, 0x4FE8), "glyphs": (0xF84F2C, 0xF86310)},
    "F": {"dir": (0x62E4, 0x6330), "glyphs": (0xF86310, 0xF88070)},
}

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "resources", "sprite_output", "glyph_arrays")

# candidate heights to try when determining geometry
HEIGHT_CANDIDATES = [22, 16, 24, 28, 32, 44, 56, 8, 14, 18, 20, 26, 30, 36, 40, 48]


def find_ptrs(img, dir_range, glyph_range):
    ptrs = []
    for off in range(dir_range[0], dir_range[1] + 4, 4):
        v = int.from_bytes(img[off:off + 4], "little")
        if glyph_range[0] <= v <= glyph_range[1]:
            ptrs.append(v)
    return sorted(set(ptrs))


def render_glyph(img, addr, size, width_px, height, bpp=2):
    off = addr - BASE
    data = img[off:off + size]
    stride = (width_px * bpp + 7) // 8
    if stride * height != size:
        return None
    im = Image.new("L", (width_px, height), 255)
    px = im.load()
    for y in range(height):
        row = data[y * stride:(y + 1) * stride]
        for x in range(width_px):
            bitidx = x * 2
            b = row[bitidx // 8]
            shift = 7 - (bitidx % 8)
            hi = (b >> shift) & 1
            lo = (b >> (shift - 1)) & 1
            px[x, y] = ((hi << 1) | lo) * 85
    return im


def best_geometry(size):
    """Find (width, height) with integer stride and sensible proportions."""
    for h in HEIGHT_CANDIDATES:
        if size % h != 0:
            continue
        stride = size // h
        # width in px at 2bpp: stride bytes = stride*4 px max; width must satisfy ceil(w*2/8)=stride
        for w in range(max(4, (stride - 1) * 4 + 1), stride * 4 + 1):
            if (w * 2 + 7) // 8 == stride:
                # prefer squarish glyphs
                if 0.3 <= w / h <= 3.0:
                    return w, h
    return None


def main():
    bin_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(__file__), "..", "resources", "sprite_output", "9135270S.bin")
    img = open(bin_path, "rb").read()
    os.makedirs(OUT_DIR, exist_ok=True)

    full_catalog = []
    for name, spec in ARRAYS.items():
        ptrs = find_ptrs(img, spec["dir"], spec["glyphs"])
        if not ptrs:
            print(f"array {name}: no pointers found")
            continue
        sizes = [ptrs[k + 1] - ptrs[k] for k in range(len(ptrs) - 1)]
        # last glyph size unknown; use median of others
        median = sorted(sizes)[len(sizes) // 2] if sizes else 110
        sizes.append(median)
        print(f"array {name}: {len(ptrs)} glyphs, 0x{ptrs[0]:06X}-0x{ptrs[-1]:06X}, "
              f"sizes {min(sizes)}-{max(sizes)}")

        d = os.path.join(OUT_DIR, f"array_{name}")
        os.makedirs(d, exist_ok=True)
        catalog = []
        for i, (g, sz) in enumerate(zip(ptrs, sizes)):
            geo = best_geometry(sz)
            if not geo:
                print(f"  glyph {i} at 0x{g:06X} size {sz}: no geometry")
                continue
            w, h = geo
            im = render_glyph(img, g, sz, w, h)
            fname = f"glyph_{i:03d}_0x{g:06X}_{w}x{h}.png"
            im.save(os.path.join(d, fname))
            catalog.append({"id": i, "address": hex(g), "size": sz,
                            "width": w, "height": h, "file": fname})

        with open(os.path.join(d, "catalog.json"), "w") as f:
            json.dump(catalog, f, indent=2)

        # contact sheet
        scale = 3
        cols = 8
        cell_w = 32 * scale + 10
        cell_h = 28 * scale + 16
        n_rows = (len(catalog) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cell_w, n_rows * cell_h), "white")
        draw = ImageDraw.Draw(sheet)
        for i, entry in enumerate(catalog):
            im = Image.open(os.path.join(d, entry["file"])).convert("RGB")
            factor = min((30 * scale) / im.width, (26 * scale) / im.height)
            im = im.resize((max(1, int(im.width * factor)), max(1, int(im.height * factor))), Image.NEAREST)
            gx, gy = (i % cols) * cell_w, (i // cols) * cell_h
            sheet.paste(im, (gx + 5, gy + 14))
            draw.text((gx + 5, gy + 2), f"{entry['id']} {entry['width']}x{entry['height']}", fill="black")
        sheet.save(os.path.join(OUT_DIR, f"array_{name}_sheet.png"))
        full_catalog.extend([{**e, "array": name} for e in catalog])
        print(f"  -> {len(catalog)} glyphs exported to {d}/")

    with open(os.path.join(OUT_DIR, "catalog_all.json"), "w") as f:
        json.dump(full_catalog, f, indent=2)
    print(f"done -> {os.path.abspath(OUT_DIR)}")


if __name__ == "__main__":
    main()
