"""Extract secondary sprite directory (18-byte records) with per-sprite geometry.

Record layout (18 bytes):
    +0   u16 LE = width in px
    +2   u16 LE = height in rows
    +4   u16 LE = stride in bytes (= ceil(width * 2 / 8), byte-padded per row)
    +6   u16 LE = bpp = 2
    +8   u24 LE = sprite address (absolute)
    +11  00
    +12  u16 LE = 0xA46E (marker)
    +14  u32 LE = 0

Sprites are packed contiguously; cell size = stride * height bytes,
which exactly matches consecutive pointer deltas (verified).

Usage:
    .venv/bin/python tools/extract_secondary_sprites.py [bin]
"""
import json
import os
import sys

from PIL import Image, ImageDraw

BASE = 0xF80000
RECORD_LEN = 18
MARKER = 0xA46E

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "resources", "sprite_output", "secondary_sprites")


def find_records(img):
    records = []
    i = 0
    while i < len(img) - RECORD_LEN:
        bpp = int.from_bytes(img[i + 6:i + 8], "little")
        marker = int.from_bytes(img[i + 12:i + 14], "little")
        ptr = int.from_bytes(img[i + 8:i + 11], "little")
        if (bpp == 2 and marker == MARKER and img[i + 11] == 0
                and img[i + 14:i + 18] == b"\x00" * 4
                and 0xF90000 <= ptr <= 0xFA0000):
            w = int.from_bytes(img[i:i + 2], "little")
            h = int.from_bytes(img[i + 2:i + 4], "little")
            stride = int.from_bytes(img[i + 4:i + 6], "little")
            if 0 < w <= 256 and 0 < h <= 256 and stride == (w * 2 + 7) // 8:
                records.append({"rec_off": i, "w": w, "h": h, "stride": stride, "addr": ptr})
                i += RECORD_LEN
                continue
        i += 1
    return records


def decode_sprite(img, rec):
    """Decode a 2bpp sprite with per-row byte padding. Returns grayscale PIL image."""
    off = rec["addr"] - BASE
    w, h, stride = rec["w"], rec["h"], rec["stride"]
    im = Image.new("L", (w, h))
    px = im.load()
    for y in range(h):
        row = img[off + y * stride: off + (y + 1) * stride]
        for x in range(w):
            bitidx = x * 2
            b = row[bitidx // 8]
            shift = 7 - (bitidx % 8)
            hi = (b >> shift) & 1
            lo = (b >> (shift - 1)) & 1
            px[x, y] = ((hi << 1) | lo) * 85
    return im


def main():
    bin_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(__file__), "..", "resources", "sprite_output", "9135270S.bin")
    img = open(bin_path, "rb").read()

    records = find_records(img)
    print(f"found {len(records)} secondary sprite records")

    # verify contiguity: cell size must match pointer delta
    for k in range(len(records) - 1):
        cell = records[k]["stride"] * records[k]["h"]
        delta = records[k + 1]["addr"] - records[k]["addr"]
        status = "OK" if cell == delta else f"MISMATCH (cell={cell}, delta={delta})"
        if cell != delta:
            print(f"  rec {k}: 0x{records[k]['addr']:06X} {status}")

    os.makedirs(OUT_DIR, exist_ok=True)
    individual = os.path.join(OUT_DIR, "individual")
    os.makedirs(individual, exist_ok=True)

    catalog = []
    for idx, rec in enumerate(records):
        im = decode_sprite(img, rec)
        name = f"sprite_{idx:03d}_0x{rec['addr']:06X}_{rec['w']}x{rec['h']}"
        im.save(os.path.join(individual, name + ".png"))
        catalog.append({
            "id": idx, "address": hex(rec["addr"]), "width": rec["w"],
            "height": rec["h"], "stride": rec["stride"], "file": name + ".png",
        })

    with open(os.path.join(OUT_DIR, "catalog.json"), "w") as f:
        json.dump(catalog, f, indent=2)

    # contact sheet, sprites scaled to fit uniform cells
    scale = 3
    cols = 8
    cell_w = 60 * scale + 10
    cell_h = 60 * scale + 18
    per_sheet = 32
    for s in range(0, len(catalog), per_sheet):
        group = catalog[s:s + per_sheet]
        n_rows = (len(group) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cell_w, n_rows * cell_h), "white")
        draw = ImageDraw.Draw(sheet)
        for i, entry in enumerate(group):
            im = Image.open(os.path.join(individual, entry["file"])).convert("RGB")
            factor = min((60 * scale) / im.width, (60 * scale) / im.height)
            im = im.resize((max(1, int(im.width * factor)), max(1, int(im.height * factor))), Image.NEAREST)
            gx, gy = (i % cols) * cell_w, (i // cols) * cell_h
            sheet.paste(im, (gx + 5, gy + 16))
            draw.text((gx + 5, gy + 2), f"{entry['id']} {entry['width']}x{entry['height']}", fill="black")
        sheet.save(os.path.join(OUT_DIR, f"contact_sheet_{s // per_sheet}.png"))

    print(f"exported {len(catalog)} sprites -> {os.path.abspath(OUT_DIR)}")


if __name__ == "__main__":
    main()
