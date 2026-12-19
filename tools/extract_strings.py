"""Extract strings from firmware and build a strings catalog (string -> address).

Two passes:
1. Message table region (file 0x79374-0x797D4): all null-terminated printable
   ASCII strings, including single-character strings (unit symbols like 'h', 'd').
2. Whole-image scan: strings >= 4 chars, to find any other string tables.

Output: resources/sprite_output/strings/strings_catalog.json + strings_catalog.txt

Usage:
    .venv/bin/python tools/extract_strings.py [bin]
"""
import json
import os
import sys

BASE = 0xF80000
TABLE_REGION = (0x79374, 0x797D4)  # file offsets of the message/string table

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "resources", "sprite_output", "strings")


def is_printable(b):
    return 0x20 <= b <= 0x7E


def extract_region(img, start, end, min_len):
    """Extract null-terminated printable ASCII strings from [start, end)."""
    strings = []
    i = start
    while i < end:
        if is_printable(img[i]):
            j = i
            while j < end and is_printable(img[j]):
                j += 1
            s = img[i:j].decode("ascii")
            if len(s) >= min_len:
                strings.append({"string": s, "file_offset": hex(i),
                                "address": hex(BASE + i), "length": len(s)})
            i = j
        else:
            i += 1
    return strings


def main():
    bin_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(__file__), "..", "resources", "sprite_output", "9135270S.bin")
    img = open(bin_path, "rb").read()
    os.makedirs(OUT_DIR, exist_ok=True)

    # Pass 1: message table (min length 1 — includes single-char unit symbols)
    table_strings = extract_region(img, TABLE_REGION[0], TABLE_REGION[1], min_len=1)
    print(f"message table: {len(table_strings)} strings")

    # Pass 2: whole image, min length 4 — find other string regions
    all_strings = extract_region(img, 0, len(img), min_len=4)
    # group by 0x1000-byte page to spot dense string regions
    from collections import Counter
    pages = Counter(s["file_offset"] and (int(s["file_offset"], 16) // 0x1000) for s in all_strings)
    dense = [(p, c) for p, c in pages.items() if c >= 8]
    print(f"whole image: {len(all_strings)} strings (>=4 chars); dense pages: "
          f"{[hex(p * 0x1000) for p, c in sorted(dense)]}")

    catalog = {
        "message_table": table_strings,
        "all_strings_min4": all_strings,
    }
    with open(os.path.join(OUT_DIR, "strings_catalog.json"), "w") as f:
        json.dump(catalog, f, indent=2)

    # human-readable TXT: message table first, then other regions
    with open(os.path.join(OUT_DIR, "strings_catalog.txt"), "w") as f:
        f.write("=== MESSAGE TABLE STRINGS (0xFF9374-0xFF97D0) ===\n")
        for s in table_strings:
            f.write(f"{s['address']}  {s['string']!r}\n")
        f.write("\n=== OTHER STRINGS (>=4 chars, whole image) ===\n")
        table_set = {s["address"] for s in table_strings}
        for s in all_strings:
            if s["address"] not in table_set:
                f.write(f"{s['address']}  {s['string']!r}\n")

    print(f"done -> {os.path.abspath(OUT_DIR)}")


if __name__ == "__main__":
    main()
