#!/usr/bin/env python3
"""bitview - bit-level viewer: bit maps of files, number breakdowns, bit-fields, integer views, unaligned bit search."""
import json
import os
import re
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import ui
from common import Parser, die, num, read_input

FIELD_COLORS = ["cyan", "magenta", "yellow", "blue", "green", "red"]


# ---------------------------------------------------------------- bit helpers
def bit_at(data, off, pack):
    """Bit number `off` counted in packing order: msb = first bit read is the MSB of the byte."""
    byte, k = divmod(off, 8)
    return (data[byte] >> (7 - k)) & 1 if pack == "msb" else (data[byte] >> k) & 1


def read_bits(data, off, width, pack):
    if off < 0 or width < 1 or off + width > len(data) * 8:
        raise ValueError("field 0x%x+%d bits is outside the data (%d bits)" % (off, width, len(data) * 8))
    v = 0
    if pack == "msb":
        for i in range(width):
            v = (v << 1) | bit_at(data, off + i, pack)
    else:
        for i in range(width):
            v |= bit_at(data, off + i, pack) << i
    return v


def parse_field(spec, pack):
    m = re.fullmatch(r"([^=:]+)=(?:@(\w+)|(\w+)\.(\w+)):(\w+)", spec.replace(" ", ""))
    if not m:
        raise ValueError("bad field '%s' (use NAME=@BITOFFSET:WIDTH or NAME=BYTE.BIT:WIDTH)" % spec)
    name, absoff, byte, bit, width = m.groups()
    width = int(width, 0)
    if absoff is not None:
        off = int(absoff, 0)
    else:
        byte, bit = int(byte, 0), int(bit, 0)
        if not 0 <= bit <= 7:
            raise ValueError("BIT must be 0-7 in '%s'" % spec)
        off = byte * 8 + ((7 - bit) if pack == "msb" else bit)
    return name, off, width


def grp(bits, size=4):
    return " ".join(bits[i:i + size] for i in range(0, len(bits), size))


# ---------------------------------------------------------------- modes
def number_mode(a, u):
    try:
        v = int(a.value, 0)
    except ValueError:
        die("--value needs a number (dec, 0x hex, 0b binary)")
    if v < 0:
        w = a.width or next(x for x in (8, 16, 32, 64) if -(1 << (x - 1)) <= v)
        v &= (1 << w) - 1
        neg_note = " (two's complement of the negative input)"
    else:
        w = a.width or next((x for x in (8, 16, 32, 64) if v < (1 << x)), 64)
        neg_note = ""
    if v >> w:
        die("value does not fit in %d bits" % w)
    bits = format(v, "0%db" % w)
    setb = [w - 1 - i for i, c in enumerate(bits) if c == "1"]
    signed = v - (1 << w) if v >> (w - 1) else v
    u.heading("Number: %s  (%d-bit)%s" % (a.value, w, neg_note))
    per = 8 if u.width >= 64 else 4
    for start in range(0, w, per):
        chunk = bits[start:start + per]
        hi = w - 1 - start
        idx = " ".join(("%2d" % (hi - i)).ljust(1) for i in range(per))
        cells = " ".join(u.c(c, "bold", "green") if c == "1" else u.c(c, "gray") for c in chunk)
        print("  %s   %s" % (u.c(idx, "gray"), ""))
        print("  %s" % " ".join((u.c(c, "bold", "green") if c == "1" else u.c(c, "gray")).rjust(1) + " " for c in chunk))
    rows = [("binary", "0b" + grp(bits)), ("hex", "0x%0*X" % (w // 4, v)), ("unsigned", "{:,}".format(v)),
            ("signed", "{:,}".format(signed)), ("octal", "0o%o" % v), ("set bits", "%d of %d" % (len(setb), w)),
            ("bit list", ", ".join(map(str, setb)) or "(none)")]
    if v:
        rows += [("lowest set", str((v & -v).bit_length() - 1)), ("highest set", str(v.bit_length() - 1)),
                 ("leading zeros", str(w - v.bit_length())), ("is power of 2", "yes" if v & (v - 1) == 0 else "no")]
    print()
    u.kv(rows, key_width=13)
    if a.flags:
        names = {}
        for spec in a.flags:
            for part in spec.split(","):
                if "=" in part:
                    n, b = part.split("=", 1)
                    names[int(b, 0)] = n.strip()
        if names:
            print()
            u.table(["Bit", "Name", "State"], [[str(b), n, u.c("SET", "bold", "green") if v >> b & 1 else u.c("clear", "gray")]
                                              for b, n in sorted(names.items())], ["r", "l", "l"], title="Flags")


def view_mode(data, base, a, u, fields):
    rowb = a.row_bytes or max(1, min(8, (u.width - 16) // 9))
    owner = {}
    for fi, (name, off, w, _v) in enumerate(fields):
        for b in range(off, off + w):
            owner[b] = fi
    u.heading("Bits  (%d bytes from 0x%x, bit weights 7..0)" % (len(data), base))
    ruler = "  ".join("7654 3210"[:9] for _ in range(rowb))
    print("  %s %s" % (u.c(" " * 8, "gray"), u.c("  ".join("7654 3210" for _ in range(rowb)), "gray")))
    for r in range(0, len(data), rowb):
        chunk = data[r:r + rowb]
        cells = []
        for j, byte in enumerate(chunk):
            s = []
            for k in range(8):
                bit = (byte >> (7 - k)) & 1
                ch = str(bit)
                fi = owner.get((r + j) * 8 + (k if a.pack == "msb" else 7 - k))
                if fi is not None:
                    ch = u.c(ch, "bold", FIELD_COLORS[fi % len(FIELD_COLORS)]) if bit else u.c(ch, FIELD_COLORS[fi % len(FIELD_COLORS)])
                else:
                    ch = u.c(ch, "bold", "white") if bit else u.c(ch, "gray")
                s.append(ch)
                if k == 3:
                    s.append(" ")
            cells.append("".join(s))
        asc = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        hx = " ".join("%02x" % b for b in chunk)
        print("  %s %s  %s" % (u.c("%08x" % (base + r), "cyan"), "  ".join(cells), u.c("|%s|" % asc, "gray")))
        if u.width >= 78:
            pass
    if rowb < len(data):
        pass
    if fields:
        print()
        u.table(["Field", "Bits", "Binary", "Hex", "Unsigned", "Signed"],
                [[u.c(f[0], FIELD_COLORS[i % len(FIELD_COLORS)]), "%d..%d" % (f[1], f[1] + f[2] - 1),
                  format(f[3], "0%db" % f[2]), "0x%X" % f[3], str(f[3]),
                  str(f[3] - (1 << f[2]) if f[3] >> (f[2] - 1) else f[3])] for i, f in enumerate(fields)],
                ["l", "r", "l", "r", "r", "r"], title="Bit-fields (%s-first packing)" % a.pack)


def ints_mode(data, base, a, u):
    n = len(data)
    rows = []
    for label, fmt in (("u8", "B"), ("i8", "b"), ("u16 LE", "<H"), ("u16 BE", ">H"), ("i16 LE", "<h"), ("i16 BE", ">h"),
                       ("u32 LE", "<I"), ("u32 BE", ">I"), ("i32 LE", "<i"), ("i32 BE", ">i"), ("f32 LE", "<f"),
                       ("f32 BE", ">f"), ("u64 LE", "<Q"), ("u64 BE", ">Q"), ("i64 LE", "<q"), ("i64 BE", ">q"),
                       ("f64 LE", "<d"), ("f64 BE", ">d")):
        sz = struct.calcsize(fmt)
        if sz <= n:
            v = struct.unpack_from(fmt, data, 0)[0]
            rows.append([label, ("%.7g" % v) if fmt[-1] in "fd" else "{:,}".format(v),
                         ("0x%0*X" % (sz * 2, v & ((1 << (sz * 8)) - 1))) if fmt[-1] not in "fd" else "-"])
    u.heading("Integer views of %d byte(s) at 0x%x: %s" % (min(n, 8), base, " ".join("%02x" % b for b in data[:8])))
    u.table(["Type", "Value", "Hex"], rows, ["l", "r", "r"])


def search_mode(data, base, a, u):
    pat = a.search.replace(" ", "").replace("_", "")
    if not re.fullmatch(r"[01?]+", pat):
        die("--search takes 0, 1 and ? (wildcard), e.g. 1011?001")
    if len(data) > a.max_mb * 1024 * 1024:
        die("search window larger than %d MB (use -o/-n or --max-mb)" % a.max_mb)
    bits = "".join(format(b, "08b") for b in data)
    if a.pack == "lsb":
        bits = "".join(format(b, "08b")[::-1] for b in data)
    rx = re.compile("(?=(%s))" % pat.replace("?", "."))
    hits = [m.start() for m in rx.finditer(bits)]
    u.heading("Bit search '%s' (%s-first)  %d match(es)" % (pat, a.pack, len(hits)))
    rows = []
    for h in hits[:a.max_hits]:
        byte, k = divmod(h, 8)
        rows.append(["0x%x" % (base + byte), str(k), str(base * 8 + h), "yes" if k == 0 else u.c("no", "yellow")])
    if rows:
        u.table(["Byte", "Bit", "Bit offset", "Byte-aligned"], rows, ["r", "r", "r", "l"])
    if len(hits) > a.max_hits:
        print(u.c("... %d more (raise --max-hits)" % (len(hits) - a.max_hits), "gray"))


def main():
    p = Parser("bitview", "Bit-level viewer: bit maps, number breakdowns, bit-fields, integer views, unaligned search.", [
        "bitview firmware.bin -n 16                      # bit map of the first 16 bytes",
        "bitview -v 0x8c000000                           # break a number into bits",
        "bitview -v 0b10110 -W 8 -F 'EXEC=0,READ=2'      # decode flag names",
        "bitview hdr.bin -n 8 -F 'ver=@0:4' -F 'len=0.3:12'   # bit-fields in a header",
        "bitview data.bin -o 0x40 --ints                 # all int/float views at an offset",
        "bitview data.bin -s 1011?001 --max-hits 20      # unaligned bit-pattern search",
        "bitview stream.bin --pack lsb -F 'x=@3:5'       # LSB-first (DEFLATE-style) fields",
    ])
    p.add_argument("file", nargs="?", help="input file, or - for stdin (not needed with -v)")
    p.add_argument("-v", "--value", help="number mode: break a number into bits (dec, 0x, 0b)")
    p.add_argument("-W", "--width", type=int, choices=(8, 16, 32, 64), help="number mode: bit width (default: smallest fit)")
    p.add_argument("-F", "--field", action="append", default=[], metavar="SPEC",
                   help="file mode: NAME=@BITOFFSET:WIDTH or NAME=BYTE.BIT:WIDTH (repeatable). "
                        "Number mode: comma list NAME=BIT to name flag bits")
    p.add_argument("-o", "--offset", type=num, default=0, help="start at this byte offset")
    p.add_argument("-n", "--length", type=num, default=None, help="bytes to show (default 16 for the bit map)")
    p.add_argument("-b", "--row-bytes", type=int, default=0, help="bytes per row (default: fits the screen)")
    p.add_argument("--pack", choices=("msb", "lsb"), default="msb",
                   help="bit order for fields/search: msb = first bit is the MSB (network order, default); "
                        "lsb = first bit is the LSB (DEFLATE / little-endian bit-fields)")
    p.add_argument("--ints", action="store_true", help="show int/float interpretations of the bytes at -o")
    p.add_argument("-s", "--search", metavar="BITS", help="find a bit pattern (0/1/? wildcard) at any bit offset")
    p.add_argument("--max-hits", type=int, default=50, help="limit for --search results (default 50)")
    p.add_argument("--max-mb", type=int, default=4, help="largest window for --search (default 4 MB)")
    p.add_argument("--json", action="store_true", help="JSON output for -F / -v")
    ui.add_args(p)
    a = p.parse_args()
    u = ui.UI(a)
    a.flags = a.field if a.value is not None else []

    if a.value is not None:
        if a.json:
            v = int(a.value, 0)
            w = a.width or next((x for x in (8, 16, 32, 64) if v < (1 << x)), 64)
            print(json.dumps({"value": v, "width": w, "binary": format(v & ((1 << w) - 1), "0%db" % w),
                              "set_bits": [w - 1 - i for i, c in enumerate(format(v & ((1 << w) - 1), "0%db" % w)) if c == "1"]}))
            return
        number_mode(a, u)
        return
    if not a.file:
        p.error("give a FILE (or use -v VALUE)")
    default_len = None if (a.search or a.ints) else (a.length if a.length is not None else 16)
    if a.field and a.length is None and not (a.search or a.ints):
        need = 0                                    # widen the default window so every field is inside it
        for spec in a.field:
            try:
                _n, _o, _w = parse_field(spec, a.pack)
                need = max(need, (_o + _w + 7) // 8)
            except ValueError:
                pass
        if 16 < need <= 512:
            default_len = need
    try:
        data = read_input(a.file, a.offset, a.length if a.length is not None else default_len)
    except OSError as e:
        die(str(e))
    if not data:
        die("no data at that offset")

    if a.search:
        if a.length is None:
            data = read_input(a.file, a.offset, None)
        search_mode(data, a.offset, a, u)
        return
    if a.ints:
        ints_mode(data, a.offset, a, u)
        return
    fields = []
    for spec in a.field:
        try:
            name, off, w = parse_field(spec, a.pack)
            fields.append((name, off, w, read_bits(data, off, w, a.pack)))
        except ValueError as e:
            die(str(e) + ("  (use -n LENGTH to read more bytes, or -o OFFSET to move the window)" if a.length is None else ""))
    if a.json and fields:
        print(json.dumps([{"name": n, "bit_offset": o, "width": w, "value": v} for n, o, w, v in fields], indent=2))
        return
    view_mode(data, a.offset, a, u, fields)
    if a.length is None and a.file != "-" and os.path.getsize(a.file) - a.offset > len(data):
        print(u.c("\nshowing the first %d byte(s); use -n to see more" % len(data), "gray"))


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
