#!/usr/bin/env python3
"""elfinfo - parse ELF headers, segments, sections and dynamic info (stdlib only)."""
import json
import struct

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die

MACHINES = {3: "x86", 8: "MIPS", 20: "PowerPC", 40: "ARM", 62: "x86-64",
            183: "AArch64", 243: "RISC-V"}
ETYPES = {0: "NONE", 1: "REL (relocatable)", 2: "EXEC", 3: "DYN (shared/PIE)", 4: "CORE"}
PTYPES = {0: "NULL", 1: "LOAD", 2: "DYNAMIC", 3: "INTERP", 4: "NOTE", 5: "SHLIB",
          6: "PHDR", 7: "TLS", 0x6474e550: "GNU_EH_FRAME", 0x6474e551: "GNU_STACK",
          0x6474e552: "GNU_RELRO"}
STYPES = {0: "NULL", 1: "PROGBITS", 2: "SYMTAB", 3: "STRTAB", 4: "RELA", 5: "HASH",
          6: "DYNAMIC", 7: "NOTE", 8: "NOBITS", 9: "REL", 11: "DYNSYM",
          14: "INIT_ARRAY", 15: "FINI_ARRAY"}
DTAGS = {1: "NEEDED", 14: "SONAME", 15: "RPATH", 29: "RUNPATH"}


def cstr(buf, off):
    end = buf.find(b"\x00", off)
    return buf[off:end if end != -1 else len(buf)].decode("utf-8", "replace")


def pflags(f):
    return ("R" if f & 4 else "-") + ("W" if f & 2 else "-") + ("X" if f & 1 else "-")


def parse(data):
    if data[:4] != b"\x7fELF":
        die("not an ELF file")
    is64 = data[4] == 2
    en = "<" if data[5] == 1 else ">"
    if is64:
        h = struct.unpack_from(en + "HHIQQQIHHHHHH", data, 16)
    else:
        h = struct.unpack_from(en + "HHIIIIIHHHHHH", data, 16)
    (e_type, e_machine, _v, entry, phoff, shoff, _fl,
     _eh, phentsize, phnum, shentsize, shnum, shstrndx) = h
    info = {
        "class": "ELF64" if is64 else "ELF32",
        "endian": "little" if en == "<" else "big",
        "type": ETYPES.get(e_type, str(e_type)),
        "machine": MACHINES.get(e_machine, str(e_machine)),
        "entry": entry,
        "segments": [], "sections": [], "dynamic": [],
    }
    for i in range(phnum):
        o = phoff + i * phentsize
        if is64:
            t, fl, off, va, _pa, fsz, msz, al = struct.unpack_from(en + "IIQQQQQQ", data, o)
        else:
            t, off, va, _pa, fsz, msz, fl, al = struct.unpack_from(en + "IIIIIIII", data, o)
        info["segments"].append({"type": PTYPES.get(t, hex(t)), "flags": pflags(fl), "offset": off,
                                 "vaddr": va, "filesz": fsz, "memsz": msz, "align": al})
    raw = []
    for i in range(shnum):
        o = shoff + i * shentsize
        if is64:
            nm, t, fl, addr, off, sz, link, _inf, _al, _es = struct.unpack_from(en + "IIQQQQIIQQ", data, o)
        else:
            nm, t, fl, addr, off, sz, link, _inf, _al, _es = struct.unpack_from(en + "IIIIIIIIII", data, o)
        raw.append((nm, t, fl, addr, off, sz, link))
    if raw and shstrndx < len(raw):
        so, ss = raw[shstrndx][4], raw[shstrndx][5]
        strtab = data[so:so + ss]
        for nm, t, fl, addr, off, sz, link in raw:
            info["sections"].append({"name": cstr(strtab, nm), "type": STYPES.get(t, hex(t)),
                                     "addr": addr, "offset": off, "size": sz})
    for nm, t, fl, addr, off, sz, link in raw:
        if t == 6 and link < len(raw):
            so, ss = raw[link][4], raw[link][5]
            st = data[so:so + ss]
            esz = 16 if is64 else 8
            for k in range(0, sz, esz):
                tag, val = struct.unpack_from(en + ("qQ" if is64 else "iI"), data, off + k)
                if tag == 0:
                    break
                if tag in DTAGS:
                    info["dynamic"].append({"tag": DTAGS[tag], "value": cstr(st, val)})
    segs = info["segments"]
    stack = [s for s in segs if s["type"] == "GNU_STACK"]
    info["checks"] = {
        "PIE": e_type == 3,
        "NX": bool(stack) and "X" not in stack[0]["flags"],
        "RELRO": any(s["type"] == "GNU_RELRO" for s in segs),
        "stripped": not any(s["name"] == ".symtab" for s in info["sections"]),
        "16KB_aligned": all(s["align"] >= 0x4000 for s in segs if s["type"] == "LOAD"),
    }
    return info


def main():
    p = Parser("elfinfo", "Inspect ELF binaries: header, segments, sections, libs, hardening.", [
        "elfinfo /bin/ls",
        "elfinfo lib.so -d              # needed libraries",
        "elfinfo a.out -l -S",
        "elfinfo a.out -c               # hardening checks",
        "elfinfo a.out -a --json",
    ])
    p.add_argument("file", help="ELF file path")
    p.add_argument("-H", "--header", action="store_true", help="show ELF header (default)")
    p.add_argument("-l", "--segments", action="store_true", help="show program headers (segments)")
    p.add_argument("-S", "--sections", action="store_true", help="show section headers")
    p.add_argument("-d", "--dynamic", action="store_true", help="show NEEDED/SONAME/RPATH entries")
    p.add_argument("-c", "--checks", action="store_true", help="show PIE / NX / RELRO / stripped")
    p.add_argument("-a", "--all", action="store_true", help="show everything")
    p.add_argument("--json", action="store_true", help="JSON output")
    a = p.parse_args()

    try:
        with open(a.file, "rb") as f:
            data = f.read()
    except OSError as e:
        die(str(e))
    try:
        info = parse(data)
    except (struct.error, IndexError):
        die("truncated or malformed ELF")

    if a.json:
        print(json.dumps(info, indent=2))
        return
    show_all = a.all
    if not any((a.header, a.segments, a.sections, a.dynamic, a.checks, a.all)):
        a.header = True
    if a.header or show_all:
        print("Class   : %s (%s-endian)" % (info["class"], info["endian"]))
        print("Type    : %s" % info["type"])
        print("Machine : %s" % info["machine"])
        print("Entry   : 0x%x" % info["entry"])
    if a.segments or show_all:
        print("\nSegments:")
        print("  %-14s %-4s %-12s %-12s %-10s" % ("TYPE", "FLG", "OFFSET", "VADDR", "FILESZ"))
        for s in info["segments"]:
            print("  %-14s %-4s 0x%-10x 0x%-10x 0x%-8x" % (s["type"], s["flags"], s["offset"], s["vaddr"], s["filesz"]))
    if a.sections or show_all:
        print("\nSections:")
        print("  %-20s %-10s %-12s %-10s" % ("NAME", "TYPE", "ADDR", "SIZE"))
        for s in info["sections"]:
            print("  %-20s %-10s 0x%-10x 0x%-8x" % (s["name"], s["type"], s["addr"], s["size"]))
    if a.dynamic or show_all:
        print("\nDynamic:")
        for d in info["dynamic"] or [{"tag": "-", "value": "(none)"}]:
            print("  %-8s %s" % (d["tag"], d["value"]))
    if a.checks or show_all:
        print("\nChecks:")
        for k, v in info["checks"].items():
            print("  %-9s %s" % (k, "yes" if v else "no"))


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
