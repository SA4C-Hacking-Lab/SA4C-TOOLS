#!/usr/bin/env python3
"""strx - extract printable strings (ASCII / UTF-16LE) from binaries."""
import json
import re

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die, read_input


def main():
    p = Parser("strx", "Extract printable strings from binary files.", [
        "strx a.out",
        "strx a.out -n 8 -e both -o",
        "strx lib.so -g 'https?://' -u",
        "strx a.out --json --count",
    ])
    p.add_argument("file", help="file path, or - for stdin")
    p.add_argument("-n", "--min", type=int, default=4, help="minimum length (default 4)")
    p.add_argument("-e", "--encoding", choices=["ascii", "utf16", "both"], default="ascii",
                   help="string encoding to look for (default ascii)")
    p.add_argument("-o", "--offsets", action="store_true", help="show file offsets")
    p.add_argument("-x", "--hex-offsets", action="store_true", help="show offsets in hex (implies -o)")
    p.add_argument("-g", "--grep", metavar="REGEX", help="only strings matching this regex")
    p.add_argument("-i", "--ignore-case", action="store_true", help="case-insensitive --grep")
    p.add_argument("-v", "--invert", action="store_true", help="invert --grep match")
    p.add_argument("-u", "--unique", action="store_true", help="remove duplicates")
    p.add_argument("-s", "--sort", action="store_true", help="sort output alphabetically")
    p.add_argument("-l", "--max-len", type=int, default=0, help="truncate strings to this length (0 = off)")
    p.add_argument("--count", action="store_true", help="print only the number of strings")
    p.add_argument("--json", action="store_true", help="JSON output")
    a = p.parse_args()

    if a.min < 1:
        die("--min must be >= 1")
    try:
        data = read_input(a.file)
    except OSError as e:
        die(str(e))

    found = []
    if a.encoding in ("ascii", "both"):
        for m in re.finditer(rb"[\x20-\x7e\t]{%d,}" % a.min, data):
            found.append((m.start(), "a", m.group().decode("ascii")))
    if a.encoding in ("utf16", "both"):
        for m in re.finditer(rb"(?:[\x20-\x7e]\x00){%d,}" % a.min, data):
            found.append((m.start(), "w", m.group().decode("utf-16le")))
    found.sort()

    if a.grep:
        try:
            rx = re.compile(a.grep, re.I if a.ignore_case else 0)
        except re.error as e:
            die("bad regex: %s" % e)
        found = [f for f in found if bool(rx.search(f[2])) != a.invert]

    if a.unique:
        seen, out = set(), []
        for f in found:
            if f[2] not in seen:
                seen.add(f[2])
                out.append(f)
        found = out
    if a.sort:
        found.sort(key=lambda f: f[2])
    if a.max_len:
        found = [(o, k, s[:a.max_len]) for o, k, s in found]

    if a.count:
        print(len(found))
        return
    if a.json:
        print(json.dumps([{"offset": o, "enc": k, "string": s} for o, k, s in found], indent=2))
        return
    show_off = a.offsets or a.hex_offsets
    for o, k, s in found:
        if show_off:
            off = ("0x%08x" % o) if a.hex_offsets else ("%10d" % o)
            tag = " [w]" if (a.encoding == "both" and k == "w") else ""
            print("%s%s  %s" % (off, tag, s))
        else:
            print(s)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
