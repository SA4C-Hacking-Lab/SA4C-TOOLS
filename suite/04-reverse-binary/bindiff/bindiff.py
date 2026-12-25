#!/usr/bin/env python3
"""bindiff - compare two binary files byte by byte (streaming, low memory)."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die, num, paint, use_color

CHUNK = 1 << 20


def compare(pa, pb, offset, length, gap, max_list):
    sa, sb = os.path.getsize(pa), os.path.getsize(pb)
    common = max(0, min(sa, sb) - offset)
    if length is not None:
        common = min(common, length)
    ranges, listed, diff, pos = [], [], 0, offset
    remaining = common
    with open(pa, "rb") as fa, open(pb, "rb") as fb:
        fa.seek(offset)
        fb.seek(offset)
        while remaining > 0:
            n = min(CHUNK, remaining)
            ca, cb = fa.read(n), fb.read(n)
            if not ca or not cb:
                break
            if ca != cb:
                for i in range(min(len(ca), len(cb))):
                    if ca[i] != cb[i]:
                        diff += 1
                        p = pos + i
                        if ranges and p - ranges[-1][1] <= gap:
                            ranges[-1][1] = p + 1
                        else:
                            ranges.append([p, p + 1])
                        if len(listed) < max_list:
                            listed.append((p, ca[i], cb[i]))
            pos += len(ca)
            remaining -= len(ca)
    tail = 0 if length is not None else abs(sa - sb)
    return {"size_a": sa, "size_b": sb, "offset": offset, "compared": common - remaining,
            "diff_bytes": diff, "ranges": ranges, "listed": listed,
            "tail_bytes": tail, "tail_in": "A" if sa > sb else "B"}


def hex_range(pa, pb, s, e, ctx, color, width=16):
    lo = max(0, s - ctx)
    lo -= lo % width
    hi = e + ctx
    with open(pa, "rb") as fa, open(pb, "rb") as fb:
        for line in range(lo, hi, width):
            fa.seek(line)
            fb.seek(line)
            ba, bb = fa.read(width), fb.read(width)
            if not ba and not bb:
                break
            for tag, mine, other in (("A", ba, bb), ("B", bb, ba)):
                cells, marks = [], []
                for i in range(width):
                    if i < len(mine):
                        diff = i >= len(other) or mine[i] != other[i]
                        cell = "%02x" % mine[i]
                        cells.append(paint(cell, "31" if tag == "A" else "32", color) if diff and color else cell)
                        marks.append("^^" if diff else "  ")
                    else:
                        cells.append("  ")
                        marks.append("  ")
                print("%s %08x  %s" % (tag, line, " ".join(cells)))
                if not color and tag == "B":
                    print("            %s" % " ".join(marks))
        print()


def main():
    p = Parser("bindiff", "Compare two binary files byte by byte. Exit code 0 = identical, 1 = different.", [
        "bindiff old.so new.so",
        "bindiff a.bin b.bin -r --gap 8          # merged difference ranges",
        "bindiff a.bin b.bin -x -C 8 -m 5        # hex view of first 5 ranges",
        "bindiff a.bin b.bin -l --max-list 50    # list differing bytes",
        "bindiff a.bin b.bin -o 0x1000 -n 0x200  # compare only a window",
        "bindiff a.bin b.bin -q && echo same",
    ])
    p.add_argument("file_a", help="first file")
    p.add_argument("file_b", help="second file")
    p.add_argument("-o", "--offset", type=num, default=0, help="start comparing at this offset")
    p.add_argument("-n", "--length", type=num, default=None, help="compare only this many bytes")
    p.add_argument("-r", "--ranges", action="store_true", help="list differing ranges")
    p.add_argument("-g", "--gap", type=int, default=0, help="merge ranges separated by <= N equal bytes (default 0)")
    p.add_argument("-l", "--list", action="store_true", help="list individual differing bytes (A -> B)")
    p.add_argument("--max-list", type=int, default=200, help="limit for --list (default 200)")
    p.add_argument("-x", "--hex", action="store_true", help="side-by-side hex view of differing ranges")
    p.add_argument("-C", "--context", type=int, default=8, help="context bytes around each range for -x (default 8)")
    p.add_argument("-m", "--max-ranges", type=int, default=20, help="max ranges to show for -r/-x (default 20)")
    p.add_argument("-q", "--quiet", action="store_true", help="no output, only exit code")
    p.add_argument("--json", action="store_true", help="JSON output")
    a = p.parse_args()

    for f in (a.file_a, a.file_b):
        if not os.path.isfile(f):
            die("not a file: %s" % f)
    r = compare(a.file_a, a.file_b, a.offset, a.length, a.gap, a.max_list if a.list else 0)
    same = r["diff_bytes"] == 0 and r["tail_bytes"] == 0
    if a.quiet:
        sys.exit(0 if same else 1)
    color = use_color(a)
    if a.json:
        out = dict(r)
        out["identical"] = same
        out["listed"] = [{"offset": o, "a": x, "b": y} for o, x, y in r["listed"]]
        print(json.dumps(out, indent=2))
        sys.exit(0 if same else 1)

    pct = (100.0 * r["diff_bytes"] / r["compared"]) if r["compared"] else 0.0
    print("A : %s (%d bytes)" % (a.file_a, r["size_a"]))
    print("B : %s (%d bytes)" % (a.file_b, r["size_b"]))
    print("Compared  : %d bytes from 0x%x" % (r["compared"], r["offset"]))
    print("Different : %d bytes (%.2f%%) in %d range(s)" % (r["diff_bytes"], pct, len(r["ranges"])))
    if r["ranges"]:
        print("First diff: 0x%x" % r["ranges"][0][0])
    if r["tail_bytes"]:
        print("Size diff : %s has %d extra byte(s) at the end" % (r["tail_in"], r["tail_bytes"]))
    print(paint("IDENTICAL", "32", color) if same else paint("DIFFERENT", "31", color))

    if a.ranges:
        print("\nRanges:")
        for s, e in r["ranges"][:a.max_ranges]:
            print("  0x%08x - 0x%08x  (%d bytes)" % (s, e - 1, e - s))
        if len(r["ranges"]) > a.max_ranges:
            print("  ... %d more (raise --max-ranges)" % (len(r["ranges"]) - a.max_ranges))
    if a.list:
        print("\nBytes (offset: A -> B):")
        for o, x, y in r["listed"]:
            print("  0x%08x: %02x -> %02x" % (o, x, y))
        if r["diff_bytes"] > len(r["listed"]):
            print("  ... %d more (raise --max-list)" % (r["diff_bytes"] - len(r["listed"])))
    if a.hex:
        print()
        for s, e in r["ranges"][:a.max_ranges]:
            print("--- range 0x%x - 0x%x ---" % (s, e - 1))
            hex_range(a.file_a, a.file_b, s, e, a.context, color)
    sys.exit(0 if same else 1)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
