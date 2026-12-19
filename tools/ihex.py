"""Intel Hex (.0pa) parser -> flat binary image.

Usage:
    python3 tools/ihex.py resources/9135270S.0pa resources/sprite_output/9135270S.bin
"""
import sys


def parse_ihex(path):
    """Parse Intel Hex file. Returns (memory dict {addr: byte}, start_addr or None)."""
    memory = {}
    upper = 0  # upper 16 bits from type 04 records
    base = 0   # base from type 02 records (segment << 4)
    start_addr = None

    with open(path, "r", encoding="latin-1") as f:
        for lineno, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            if not line.startswith(":"):
                # comment/header lines in .0pa files
                continue
            try:
                raw = bytes.fromhex(line[1:])
            except ValueError:
                continue
            length = raw[0]
            address = (raw[1] << 8) | raw[2]
            rectype = raw[3]
            data = raw[4:4 + length]
            checksum = raw[4 + length]
            if (sum(raw) & 0xFF) != 0:
                print(f"warning: checksum mismatch at line {lineno}", file=sys.stderr)

            if rectype == 0x00:  # data
                abs_addr = upper | base | address
                for i, b in enumerate(data):
                    memory[abs_addr + i] = b
            elif rectype == 0x01:  # EOF
                break
            elif rectype == 0x02:  # extended segment address
                base = int.from_bytes(data, "big") << 4
            elif rectype == 0x04:  # extended linear address
                upper = int.from_bytes(data, "big") << 16
            elif rectype == 0x05:  # start linear address
                start_addr = int.from_bytes(data, "big")
            elif rectype == 0x03:  # start segment address
                start_addr = int.from_bytes(data, "big")
    return memory, start_addr


def to_binary(memory, base=None, pad=0xFF):
    """Flatten memory dict into bytes starting at `base` (default: lowest address)."""
    if not memory:
        raise ValueError("no data records found")
    if base is None:
        base = min(memory)
    end = max(memory) + 1
    out = bytearray([pad] * (end - base))
    for addr, b in memory.items():
        out[addr - base] = b
    return bytes(out), base


def main():
    src, dst = sys.argv[1], sys.argv[2]
    memory, start = parse_ihex(src)
    if not memory:
        print("no data records found")
        sys.exit(1)
    lo, hi = min(memory), max(memory)
    types = {}
    print(f"data bytes: {len(memory)}")
    print(f"address range: 0x{lo:06X} - 0x{hi:06X}")
    if start is not None:
        print(f"start address: 0x{start:06X}")

    image, base = to_binary(memory)
    import os
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "wb") as f:
        f.write(image)
    print(f"wrote {len(image)} bytes (base 0x{base:06X}) -> {dst}")


if __name__ == "__main__":
    main()
