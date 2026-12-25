#!/usr/bin/env python3
"""peinfo - inspect Windows PE files (EXE/DLL/SYS): headers, sections, imports, exports."""
import json
import math
import os
import struct
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die

MACHINES = {0x14c: "x86 (i386)", 0x8664: "x86-64", 0x1c0: "ARM", 0x1c4: "ARMv7 (Thumb-2)",
            0xaa64: "ARM64", 0x200: "IA-64"}
SUBSYS = {1: "Native", 2: "Windows GUI", 3: "Windows Console", 9: "Windows CE", 10: "EFI Application"}
DIRNAMES = ["Export", "Import", "Resource", "Exception", "Security", "BaseReloc", "Debug",
            "Architecture", "GlobalPtr", "TLS", "LoadConfig", "BoundImport", "IAT",
            "DelayImport", "CLR", "Reserved"]


def entropy(buf):
    if not buf:
        return 0.0
    c = [0] * 256
    for b in buf:
        c[b] += 1
    n = len(buf)
    return -sum(x / n * math.log2(x / n) for x in c if x)


def parse(data):
    if data[:2] != b"MZ":
        die("not a PE file (missing MZ)")
    u16 = lambda o: struct.unpack_from("<H", data, o)[0]
    u32 = lambda o: struct.unpack_from("<I", data, o)[0]
    u64 = lambda o: struct.unpack_from("<Q", data, o)[0]
    pe = u32(0x3c)
    if data[pe:pe + 4] != b"PE\0\0":
        die("missing PE signature")
    c = pe + 4
    machine, nsec, ts, _sp, _ns, optsz, chars = struct.unpack_from("<HHIIIHH", data, c)
    opt = c + 20
    magic = u16(opt)
    if magic not in (0x10b, 0x20b):
        die("unknown optional header magic 0x%x" % magic)
    p64 = magic == 0x20b
    entry = u32(opt + 16)
    base = u64(opt + 24) if p64 else u32(opt + 28)
    subsystem = u16(opt + 68)
    dllch = u16(opt + 70)
    nrva = u32(opt + (108 if p64 else 92))
    dd = opt + (112 if p64 else 96)
    dirs = [(u32(dd + 8 * i), u32(dd + 8 * i + 4)) for i in range(min(nrva, 16))]
    secoff = opt + optsz
    sections = []
    for i in range(nsec):
        o = secoff + 40 * i
        name = data[o:o + 8].split(b"\0")[0].decode("latin-1")
        vsize, vaddr, rsize, rptr = struct.unpack_from("<IIII", data, o + 8)
        fl = u32(o + 36)
        sections.append({"name": name, "vaddr": vaddr, "vsize": vsize, "rawptr": rptr, "rawsize": rsize,
                         "flags": ("R" if fl & 0x40000000 else "-") + ("W" if fl & 0x80000000 else "-") +
                                  ("X" if fl & 0x20000000 else "-"),
                         "entropy": round(entropy(data[rptr:rptr + rsize]), 3)})

    def rva2off(rva):
        for s in sections:
            if s["vaddr"] <= rva < s["vaddr"] + max(s["vsize"], s["rawsize"]):
                return rva - s["vaddr"] + s["rawptr"]
        return rva if sections and rva < min(s["rawptr"] for s in sections if s["rawptr"]) else None

    def cstr(off):
        if off is None or off >= len(data):
            return ""
        e = data.find(b"\0", off)
        return data[off:e if e != -1 else len(data)].decode("latin-1")

    imports = []
    if len(dirs) > 1 and dirs[1][0]:
        o = rva2off(dirs[1][0])
        step = 8 if p64 else 4
        n = 0
        while o is not None and o + 20 <= len(data) and n < 2000:
            oft, _t, _f, nm, ft = struct.unpack_from("<IIIII", data, o)
            if not (oft or nm or ft):
                break
            funcs = []
            t = rva2off(oft or ft)
            k = 0
            while t is not None and t + step <= len(data) and k < 20000:
                v = u64(t) if p64 else u32(t)
                if v == 0:
                    break
                if v >> (63 if p64 else 31):
                    funcs.append("#%d" % (v & 0xffff))
                else:
                    funcs.append(cstr(rva2off(v & 0x7fffffff) and rva2off(v & 0x7fffffff) + 2))
                t += step
                k += 1
            imports.append({"dll": cstr(rva2off(nm)), "functions": funcs})
            o += 20
            n += 1
    exports = {"name": "", "functions": []}
    if dirs and dirs[0][0]:
        o = rva2off(dirs[0][0])
        if o is not None and o + 40 <= len(data):
            nm, base_ord, nf, nn, af, an, ao = struct.unpack_from("<IIIIIII", data, o + 12)
            exports["name"] = cstr(rva2off(nm))
            names = {}
            for i in range(min(nn, 20000)):
                idx = struct.unpack_from("<H", data, rva2off(ao) + 2 * i)[0]
                names[idx] = cstr(rva2off(u32(rva2off(an) + 4 * i)))
            for i in range(min(nf, 20000)):
                rva = u32(rva2off(af) + 4 * i)
                if rva:
                    exports["functions"].append({"ordinal": base_ord + i, "rva": rva,
                                                 "name": names.get(i, "")})
    info = {
        "format": "PE32+" if p64 else "PE32",
        "kind": "DLL" if chars & 0x2000 else "EXE",
        "machine": MACHINES.get(machine, hex(machine)),
        "timestamp": datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "entry_rva": entry, "image_base": base,
        "subsystem": SUBSYS.get(subsystem, str(subsystem)),
        "directories": {DIRNAMES[i]: {"rva": r, "size": s} for i, (r, s) in enumerate(dirs) if r or s},
        "sections": sections, "imports": imports, "exports": exports,
        "checks": {
            "ASLR": bool(dllch & 0x40), "HighEntropyVA": bool(dllch & 0x20),
            "DEP/NX": bool(dllch & 0x100), "NoSEH": bool(dllch & 0x400),
            "CFG": bool(dllch & 0x4000),
            "Signed": len(dirs) > 4 and dirs[4][1] > 0,
            ".NET": len(dirs) > 14 and dirs[14][1] > 0,
        },
    }
    return info


def main():
    p = Parser("peinfo", "Inspect PE files: header, sections, imports, exports, mitigations.", [
        "peinfo app.exe",
        "peinfo app.exe -S -E            # sections with entropy",
        "peinfo lib.dll -i -g Crypt      # imports filtered by name",
        "peinfo lib.dll -e",
        "peinfo app.exe -c",
        "peinfo app.exe -a --json",
    ])
    p.add_argument("file", help="PE file path")
    p.add_argument("-H", "--header", action="store_true", help="show main header (default)")
    p.add_argument("-S", "--sections", action="store_true", help="list sections")
    p.add_argument("-E", "--entropy", action="store_true", help="include per-section entropy (with -S)")
    p.add_argument("-i", "--imports", action="store_true", help="list imported DLLs and functions")
    p.add_argument("-e", "--exports", action="store_true", help="list exported functions")
    p.add_argument("-d", "--dirs", action="store_true", help="list data directories")
    p.add_argument("-c", "--checks", action="store_true", help="show ASLR/DEP/CFG/signed/.NET flags")
    p.add_argument("-g", "--grep", metavar="TEXT", help="filter imports/exports by substring (case-insens.)")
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
    except (struct.error, TypeError):
        die("truncated or malformed PE")
    if a.json:
        print(json.dumps(info, indent=2))
        return
    if not any((a.header, a.sections, a.imports, a.exports, a.dirs, a.checks, a.all)):
        a.header = True
    flt = (a.grep or "").lower()
    if a.header or a.all:
        print("Format    : %s %s" % (info["format"], info["kind"]))
        print("Machine   : %s" % info["machine"])
        print("Compiled  : %s" % info["timestamp"])
        print("Subsystem : %s" % info["subsystem"])
        print("ImageBase : 0x%x" % info["image_base"])
        print("Entry RVA : 0x%x" % info["entry_rva"])
    if a.sections or a.all:
        print("\nSections:")
        print("  %-9s %-10s %-10s %-10s %-4s%s" % ("NAME", "VADDR", "VSIZE", "RAWSIZE", "FLG",
                                                   "  ENTROPY" if a.entropy or a.all else ""))
        for s in info["sections"]:
            print("  %-9s 0x%-8x 0x%-8x 0x%-8x %-4s%s" % (
                s["name"], s["vaddr"], s["vsize"], s["rawsize"], s["flags"],
                "  %.3f" % s["entropy"] if a.entropy or a.all else ""))
    if a.dirs or a.all:
        print("\nData directories:")
        for k, v in info["directories"].items():
            print("  %-12s rva=0x%-8x size=0x%x" % (k, v["rva"], v["size"]))
    if a.imports or a.all:
        print("\nImports:")
        for im in info["imports"]:
            fn = [f for f in im["functions"] if flt in f.lower()] if flt else im["functions"]
            if flt and not fn and flt not in im["dll"].lower():
                continue
            print("  %s (%d)" % (im["dll"], len(im["functions"])))
            for f in fn:
                print("      %s" % f)
        if not info["imports"]:
            print("  (none)")
    if a.exports or a.all:
        print("\nExports: %s" % (info["exports"]["name"] or "(none)"))
        for f in info["exports"]["functions"]:
            if flt and flt not in f["name"].lower():
                continue
            print("  %5d  0x%08x  %s" % (f["ordinal"], f["rva"], f["name"]))
    if a.checks or a.all:
        print("\nMitigations / traits:")
        for k, v in info["checks"].items():
            print("  %-14s %s" % (k, "yes" if v else "no"))


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
