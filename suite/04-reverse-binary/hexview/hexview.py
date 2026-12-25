#!/usr/bin/env python3
"""hexview - hex dump with offsets, grouping and byte search."""
import json
import sys

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die, num, paint, read_input, use_color


def main():
    p = Parser("hexview", "Hex dump of a file or stdin, with search.", [
        "hexview a.out",
        "hexview a.out -o 0x100 -n 64 -w 8",
        "hexview a.out -f 7f454c46          # find byte pattern",
        "cat blob | hexview - -g 2 --upper",
    ])
    p.add_argument("file", help="file path, or - for stdin")
    p.add_argument("-o", "--offset", type=num, default=0, help="start offset (dec or 0x hex)")
    p.add_argument("-n", "--length", type=num, default=None, help="number of bytes to read")
    p.add_argument("-w", "--width", type=int, default=16, help="bytes per line (default 16)")
    p.add_argument("-g", "--group", type=int, default=1, help="bytes per group (default 1)")
    p.add_argument("--no-ascii", action="store_true", help="hide ASCII column")
    p.add_argument("--no-offset", action="store_true", help="hide offset column")
    p.add_argument("--upper", action="store_true", help="uppercase hex digits")
    p.add_argument("-f", "--find", metavar="HEX", help="search hex bytes (e.g. 4d5a) and list offsets")
    p.add_argument("-t", "--text", metavar="STR", help="search an ASCII string and list offsets")
    p.add_argument("--json", action="store_true", help="JSON output for --find/--text")
    a = p.parse_args()

    if a.width < 1 or a.group < 1:
        die("--width and --group must be >= 1")
    try:
        data = read_input(a.file, a.offset, a.length)
    except OSError as e:
        die(str(e))
    color = use_color(a)

    pat = None
    if a.find:
        try:
            pat = bytes.fromhex(a.find.replace(" ", ""))
        except ValueError:
            die("--find needs valid hex, e.g. 7f454c46")
    elif a.text:
        pat = a.text.encode()

    if pat is not None:
        hits, i = [], data.find(pat)
        while i != -1:
            hits.append(a.offset + i)
            i = data.find(pat, i + 1)
        if a.json:
            print(json.dumps({"pattern": pat.hex(), "count": len(hits), "offsets": hits}))
        else:
            for h in hits:
                print("0x%08x" % h)
            print("%d match(es)" % len(hits), file=sys.stderr)
        return

    fmt = "%02X" if a.upper else "%02x"
    for i in range(0, len(data), a.width):
        chunk = data[i:i + a.width]
        groups = []
        for g in range(0, a.width, a.group):
            part = chunk[g:g + a.group]
            groups.append("".join(fmt % b for b in part).ljust(a.group * 2))
        line = ""
        if not a.no_offset:
            line += paint("%08x" % (a.offset + i), "36", color) + "  "
        line += " ".join(groups)
        if not a.no_ascii:
            asc = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
            line += "  |" + asc + "|"
        print(line.rstrip())


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
