"""Scan firmware binary for bitmap-like regions (high 00/FF content = uncompressed 1bpp graphics)."""
import sys
from collections import Counter

BASE = 0xF80000

with open(sys.argv[1], "rb") as f:
    img = f.read()

BLOCK = 0x400  # 1 KB blocks
print(f"image: {len(img)} bytes, base 0x{BASE:06X}")
print(f"{'offset':>8} {'address':>9} {'00%':>5} {'FF%':>5} {'unique':>6}  note")
for off in range(0, len(img), BLOCK):
    block = img[off:off + BLOCK]
    c = Counter(block)
    n = len(block)
    p00 = 100.0 * c.get(0x00, 0) / n
    pFF = 100.0 * c.get(0xFF, 0) / n
    uniq = len(c)
    # bitmap-like: mostly 00/FF, few unique values
    note = ""
    if p00 + pFF > 70 and uniq <= 20:
        note = "<-- bitmap-like"
    if note or off < 0x100:
        print(f"0x{off:06X} 0x{BASE + off:06X} {p00:5.1f} {pFF:5.1f} {uniq:6d}  {note}")
