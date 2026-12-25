#!/usr/bin/env python3
"""secdump - list and dump ELF sections/segments/memory ranges (hex, raw, strings)."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die, num
from elfx import ELF, ELFError, SHT

PT = {0: "NULL", 1: "LOAD", 2: "DYNAMIC", 3: "INTERP", 4: "NOTE", 6: "PHDR", 7: "TLS",
      0x6474e550: "GNU_EH_FRAME", 0x6474e551: "GNU_STACK", 0x6474e552: "GNU_RELRO"}


def flags_str(fl):
    return ("W" if fl & 1 else "-") + ("A" if fl & 2 else "-") + ("X" if fl & 4 else "-")


def hexdump(data, base, width=16):
    for i in range(0, len(data), width):
        c = data[i:i + width]
        print("%08x  %-*s  |%s|" % (base + i, width * 3 - 1, " ".join("%02x" % b for b in c),
                                   "".join(chr(b) if 32 <= b < 127 else "." for b in c)))


def emit(data, base, a, label):
    if a.raw:
        if a.out:
            with open(a.out, "ab") as f:
                f.write(data)
        elif sys.stdout.isatty():
            die("raw output is binary; use -o FILE (or pipe it)")
        else:
            sys.stdout.buffer.write(data)
        return
    print("# %s  (%d bytes)" % (label, len(data)))
    if a.strings:
        for m in re.finditer(rb"[\x20-\x7e\t]{%d,}" % a.min, data):
            print("%08x  %s" % (base + m.start(), m.group().decode("ascii")))
    elif a.cstr:
        pos = 0
        for chunk in data.split(b"\0"):
            if chunk:
                print("%08x  %s" % (base + pos, chunk.decode("utf-8", "replace")))
            pos += len(chunk) + 1
    else:
        hexdump(data, base)
    print()


def main():
    p = Parser("secdump", "List/dump ELF sections and segments; dump by name, regex, vaddr or file offset.", [
        "secdump libfoo.so                         # list sections",
        "secdump libfoo.so -P                      # list segments",
        "secdump libfoo.so .rodata --strings -n 8",
        "secdump libfoo.so .dynstr --cstr",
        "secdump libfoo.so .text -r 0x0:64         # first 64 bytes of .text",
        "secdump libfoo.so .data --raw -o data.bin",
        "secdump libfoo.so --vaddr 0x1a40 -n 64    # bytes at a virtual address",
        "secdump libfoo.so --all -o sections/      # dump every section to files",
    ])
    p.add_argument("file", help="ELF file")
    p.add_argument("names", nargs="*", help="section name(s) to dump (e.g. .rodata)")
    p.add_argument("-l", "--list", action="store_true", help="list sections (default when nothing selected)")
    p.add_argument("-P", "--segments", action="store_true", help="list program headers (segments)")
    p.add_argument("-g", "--grep", metavar="REGEX", help="select sections whose name matches regex")
    p.add_argument("-I", "--index", type=int, action="append", default=[], help="select section by index (repeatable)")
    p.add_argument("-r", "--range", metavar="START:LEN", help="sub-range inside the selected section (offsets relative)")
    p.add_argument("--vaddr", type=num, help="dump LEN bytes at this virtual address (needs -n)")
    p.add_argument("--offset", type=num, help="dump LEN bytes at this file offset (needs -n)")
    p.add_argument("-n", "--length", type=num, default=None, help="length for --vaddr/--offset")
    p.add_argument("--hex", action="store_true", help="hex dump (default)")
    p.add_argument("--raw", action="store_true", help="raw bytes (use -o FILE)")
    p.add_argument("--strings", action="store_true", help="printable strings in the data")
    p.add_argument("--cstr", action="store_true", help="split data on NUL and print each string")
    p.add_argument("--min", type=int, default=4, help="min length for --strings (default 4)")
    p.add_argument("--all", action="store_true", help="write every section with data into the -o directory")
    p.add_argument("-o", "--out", help="output file (--raw) or directory (--all)")
    p.add_argument("--json", action="store_true", help="JSON for -l / -P")
    a = p.parse_args()

    try:
        with open(a.file, "rb") as f:
            data = f.read()
        elf = ELF(data)
    except (OSError, ELFError) as e:
        die(str(e))
    secs = elf.sections

    if a.segments:
        if a.json:
            print(json.dumps([dict(s, type=PT.get(s["type"], hex(s["type"]))) for s in elf.segments], indent=2))
        else:
            print("%-14s %-4s %-12s %-12s %-10s %-10s" % ("TYPE", "FLG", "OFFSET", "VADDR", "FILESZ", "MEMSZ"))
            for s in elf.segments:
                print("%-14s %-4s 0x%-10x 0x%-10x 0x%-8x 0x%-8x" % (
                    PT.get(s["type"], hex(s["type"])), ("R" if s["flags"] & 4 else "-") + ("W" if s["flags"] & 2 else "-") +
                    ("X" if s["flags"] & 1 else "-"), s["offset"], s["vaddr"], s["filesz"], s["memsz"]))
        return

    if a.vaddr is not None or a.offset is not None:
        if a.length is None:
            die("--vaddr/--offset need -n LENGTH")
        if a.vaddr is not None:
            off = elf.v2o(a.vaddr)
            if off is None:
                die("virtual address 0x%x is not backed by file data in any LOAD segment" % a.vaddr)
            base = a.vaddr
        else:
            off, base = a.offset, a.offset
        chunk = data[off:off + a.length]
        if not chunk:
            die("nothing at that location")
        emit(chunk, base, a, "range @ 0x%x" % base)
        return

    chosen = []
    if a.names or a.grep or a.index:
        rx = re.compile(a.grep) if a.grep else None
        for s in secs:
            if s["name"] in a.names or s["index"] in a.index or (rx and rx.search(s["name"])):
                chosen.append(s)
        if not chosen:
            die("no matching section (try: secdump %s -l)" % a.file)
    if a.all:
        if not a.out:
            die("--all needs -o DIRECTORY")
        os.makedirs(a.out, exist_ok=True)
        n = 0
        for s in (chosen or secs):
            if s["type"] in (0, 8) or not s["size"]:
                continue
            safe = re.sub(r"[^A-Za-z0-9_.-]", "_", s["name"] or "unnamed")
            with open(os.path.join(a.out, "%02d_%s.bin" % (s["index"], safe)), "wb") as f:
                f.write(data[s["offset"]:s["offset"] + s["size"]])
            n += 1
        print("wrote %d section file(s) to %s" % (n, a.out))
        return

    if not chosen or a.list:
        if not secs:
            die("no section header table (stripped); use -P, --vaddr or --offset")
        if a.json:
            print(json.dumps([dict(s, type=SHT.get(s["type"], hex(s["type"]))) for s in secs], indent=2))
            return
        print("%-4s %-22s %-10s %-12s %-10s %-9s %s" % ("IDX", "NAME", "TYPE", "ADDR", "OFFSET", "SIZE", "FLG"))
        for s in secs:
            print("%-4d %-22s %-10s 0x%-10x 0x%-8x 0x%-7x %s" % (
                s["index"], s["name"], SHT.get(s["type"], hex(s["type"])), s["addr"], s["offset"], s["size"],
                flags_str(s["flags"])))
        return

    if a.raw and a.out and os.path.exists(a.out):
        os.remove(a.out)
    for s in chosen:
        if s["type"] == 8:
            print("# %s is NOBITS (no data in file)" % s["name"], file=sys.stderr)
            continue
        off, ln = s["offset"], s["size"]
        base = s["addr"] or s["offset"]
        if a.range:
            try:
                st, rl = (int(x, 0) for x in a.range.split(":"))
            except ValueError:
                die("--range must be START:LEN, e.g. 0x10:64")
            off, ln, base = off + st, min(rl, ln - st), base + st
        emit(data[off:off + ln], base, a, "%s [%d]" % (s["name"], s["index"]))


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
