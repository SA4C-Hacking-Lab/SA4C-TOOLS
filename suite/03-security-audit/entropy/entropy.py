#!/usr/bin/env python3
"""entropy - Shannon entropy of a file, overall and per block."""
import json
import math

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die, num, paint, read_input, use_color


def shannon(buf):
    if not buf:
        return 0.0
    counts = [0] * 256
    for b in buf:
        counts[b] += 1
    n = len(buf)
    return -sum(c / n * math.log2(c / n) for c in counts if c)


def verdict(e):
    if e >= 7.5:
        return "very high (compressed/encrypted?)"
    if e >= 6.5:
        return "high (packed or dense data)"
    if e >= 4.0:
        return "medium (code / mixed data)"
    if e >= 1.0:
        return "low (text / structured)"
    return "very low (padding / zeros)"


def main():
    p = Parser("entropy", "Shannon entropy (0-8 bits/byte) of a file, with per-block map.", [
        "entropy firmware.bin",
        "entropy firmware.bin -b 4096 --map",
        "entropy a.out -b 1024 --threshold 7.2 --json",
    ])
    p.add_argument("file", help="file path, or - for stdin")
    p.add_argument("-b", "--block", type=num, default=0,
                   help="block size in bytes; 0 = whole file only (default)")
    p.add_argument("-o", "--offset", type=num, default=0, help="start offset")
    p.add_argument("-n", "--length", type=num, default=None, help="bytes to analyze")
    p.add_argument("--map", action="store_true", help="draw a bar for every block")
    p.add_argument("-t", "--threshold", type=float, default=None,
                   help="only list blocks with entropy >= value")
    p.add_argument("--width", type=int, default=32, help="bar width (default 32)")
    p.add_argument("--json", action="store_true", help="JSON output")
    a = p.parse_args()

    try:
        data = read_input(a.file, a.offset, a.length)
    except OSError as e:
        die(str(e))
    color = use_color(a)
    total = shannon(data)

    blocks = []
    if a.block > 0:
        for i in range(0, len(data), a.block):
            blocks.append((a.offset + i, shannon(data[i:i + a.block])))
        if a.threshold is not None:
            blocks = [b for b in blocks if b[1] >= a.threshold]

    if a.json:
        print(json.dumps({"bytes": len(data), "entropy": round(total, 4),
                          "verdict": verdict(total),
                          "blocks": [{"offset": o, "entropy": round(e, 4)} for o, e in blocks]},
                         indent=2))
        return

    print("size     : %d bytes" % len(data))
    print("entropy  : %.4f / 8.0000" % total)
    print("verdict  : %s" % verdict(total))
    if blocks:
        print()
        for o, e in blocks:
            line = "0x%08x  %.3f" % (o, e)
            if a.map:
                n = int(round(e / 8 * a.width))
                c = "31" if e >= 7.2 else ("33" if e >= 6.0 else "32")
                line += "  " + paint("#" * n, c, color) + "." * (a.width - n)
            print(line)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
