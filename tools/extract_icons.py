"""Extract all 112x56 icon sprites from firmware 9135270S using the sprite directory.

Sprite format (reverse engineered from 9135270S.0pa):

Directory (linked list of 22-byte records, starts at file offset 0x79C82 / addr 0xFF7C82):
    +0   u16 LE = 56   (cell height in rows)
    +2   u16 LE = 56   (cell height, duplicate)
    +4   u16 LE = 14   (bytes per row = 112 px / 8)
    +6   u16 LE = 2    (flags, constant)
    +8   u24 LE        (absolute address of icon bitmap)
    +11  7 x 00        (reserved)
    +18  u32 LE        (next record, segment-relative offset)

Icon bitmap:
    56 px wide x 56 rows, **2 bits per pixel (4 gray levels, anti-aliased)**,
    row-major, 14 bytes/row (56 px * 2 bpp / 8) = 784 bytes per icon cell
    Pixel bit order: high bit first (MSB of byte = high bit of pixel value)
    Gray mapping: 0 = black (ink), 1 = dark gray, 2 = light gray, 3 = white (background)
    Icons are packed contiguously in 784-byte cells within each flash segment.
    (The directory fields decode as: width=56, height=56, bytes/row=14, flags=2=bpp.)

Usage:
    .venv/bin/python tools/extract_icons.py [resources/sprite_output/9135270S.bin]
"""
import json
import os
import sys

from PIL import Image, ImageDraw

BASE = 0xF80000
ICON_W = 56
ICON_H = 56
BPR = 14  # bytes per row (56 px * 2 bpp / 8)
CELL = BPR * ICON_H  # 784 bytes
RECORD_LEN = 22

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "resources", "sprite_output", "icons")


def find_directory(img):
    """Scan for directory records: [w:u16][h:u16][stride:u16][bpp:u16=2][ptr24][00x7][next].
    Generalized: any geometry with stride == ceil(w*2/8), ptr anywhere in flash.
    (Found 90 records: icons actually start at 0xF88330, not 0xF8B120.)"""
    records = []
    i = 0
    while i < len(img) - RECORD_LEN:
        w = int.from_bytes(img[i:i + 2], "little")
        h = int.from_bytes(img[i + 2:i + 4], "little")
        stride = int.from_bytes(img[i + 4:i + 6], "little")
        bpp = int.from_bytes(img[i + 6:i + 8], "little")
        ptr = int.from_bytes(img[i + 8:i + 11], "little")
        if (bpp == 2 and 0 < w <= 512 and 0 < h <= 512
                and stride == (w * 2 + 7) // 8
                and 0xF80000 <= ptr <= 0xFFC000
                and img[i + 11:i + 18] == b"\x00" * 7):
            records.append({"rec_off": i, "width": w, "height": h, "stride": stride, "addr": ptr})
            i += RECORD_LEN
            continue
        i += 1
    return records


def cell_to_image(img, addr, trim=False, width=ICON_W, height=ICON_H, stride=BPR):
    """Decode one 2bpp icon cell to a grayscale image.
    trim=True crops uniform-background (value 3) padding rows/cols."""
    off = addr - BASE
    data = img[off:off + stride * height]
    im = Image.new("L", (width, height))
    px = im.load()
    for y in range(height):
        for x in range(width):
            bitidx = x * 2
            b = data[y * stride + bitidx // 8]
            shift = 7 - (bitidx % 8)
            hi = (b >> shift) & 1
            lo = (b >> (shift - 1)) & 1
            val = (hi << 1) | lo
            px[x, y] = val * 85  # 0=black ink, 85/170=grays, 255=white background
    if trim:
        # crop rows/cols that are entirely background (255) using PIL only
        gray = im.convert("L")
        # invert: background (255) -> 0, content -> >0; getbbox finds non-zero region
        inv = gray.point(lambda p: 255 - p)
        bbox = inv.getbbox()
        if bbox:
            im = im.crop(bbox)
    return im


def main():
    bin_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(__file__), "..", "resources", "sprite_output", "9135270S.bin")
    img = open(bin_path, "rb").read()

    records = find_directory(img)
    print(f"found {len(records)} icon records")

    os.makedirs(OUT_DIR, exist_ok=True)
    individual = os.path.join(OUT_DIR, "individual")
    os.makedirs(individual, exist_ok=True)

    catalog = []
    for idx, rec in enumerate(records):
        addr = rec["addr"]
        w, h = rec["width"], rec["height"]
        im = cell_to_image(img, addr, width=w, height=h, stride=rec.get("stride", (w * 2 + 7) // 8))
        im_trim = cell_to_image(img, addr, trim=True, width=w, height=h, stride=rec.get("stride", (w * 2 + 7) // 8))
        name = f"icon_{idx:03d}_0x{addr:06X}"
        im.save(os.path.join(individual, name + f"_{w}x{h}_2bpp.png"))
        im_trim.save(os.path.join(individual, name + f"_trim{im_trim.width}x{im_trim.height}.png"))
        catalog.append({
            "id": idx, "address": hex(addr), "offset": hex(addr - BASE),
            "width": w, "height": h,
            "cell": f"{w}x{h}_2bpp", "trimmed": f"{im_trim.width}x{im_trim.height}",
            "file": name + f"_{w}x{h}_2bpp.png",
        })

    # preserve previously assigned names
    catalog_path = os.path.join(OUT_DIR, "icons_catalog.json")
    if os.path.exists(catalog_path):
        old = json.load(open(catalog_path))
        old_names = {e["address"]: e.get("name") for e in old if e.get("name")}
        for e in catalog:
            if e["address"] in old_names:
                e["name"] = old_names[e["address"]]
    with open(catalog_path, "w") as f:
        json.dump(catalog, f, indent=2)

    # contact sheets: 5 cols x N rows, full cells (normalized to uniform cell size)
    scale = 4
    cols = 5
    cell_px = 56
    cell_w = cell_px * scale + 10
    cell_h = cell_px * scale + 18
    per_sheet = 25
    for s in range(0, len(catalog), per_sheet):
        group = catalog[s:s + per_sheet]
        n_rows = (len(group) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cell_w, n_rows * cell_h), "white")
        draw = ImageDraw.Draw(sheet)
        for i, entry in enumerate(group):
            im = Image.open(os.path.join(individual, entry["file"])).convert("RGB")
            factor = min((cell_px * scale) / im.width, (cell_px * scale) / im.height)
            im = im.resize((max(1, int(im.width * factor)), max(1, int(im.height * factor))), Image.NEAREST)
            gx, gy = (i % cols) * cell_w, (i // cols) * cell_h
            sheet.paste(im, (gx + 5, gy + 16))
            draw.text((gx + 5, gy + 2), f"{entry['id']} {entry['address']}", fill="black")
        sheet.save(os.path.join(OUT_DIR, f"contact_sheet_{s // per_sheet}.png"))

    print(f"exported {len(catalog)} icons -> {os.path.abspath(OUT_DIR)}")


if __name__ == "__main__":
    main()
