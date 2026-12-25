#!/usr/bin/env python3
"""machoinfo - inspect Mach-O binaries (macOS/iOS), including universal (fat) files."""
import json
import os
import struct
import sys
import uuid

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die

CPUS = {7: "x86", 0x01000007: "x86_64", 12: "ARM", 0x0100000c: "ARM64", 18: "PowerPC",
        0x01000012: "PowerPC64", 0x0200000c: "ARM64_32"}
FTYPES = {1: "OBJECT", 2: "EXECUTE", 3: "FVMLIB", 4: "CORE", 5: "PRELOAD", 6: "DYLIB",
          7: "DYLINKER", 8: "BUNDLE", 9: "DYLIB_STUB", 10: "DSYM", 11: "KEXT_BUNDLE"}
PLATFORMS = {1: "macOS", 2: "iOS", 3: "tvOS", 4: "watchOS", 5: "bridgeOS", 6: "MacCatalyst",
             7: "iOS Simulator", 8: "tvOS Simulator", 9: "watchOS Simulator", 11: "visionOS"}
LC = {0x1: "SEGMENT", 0x2: "SYMTAB", 0xb: "DYSYMTAB", 0xc: "LOAD_DYLIB", 0xd: "ID_DYLIB",
      0xe: "LOAD_DYLINKER", 0x19: "SEGMENT_64", 0x1b: "UUID", 0x1d: "CODE_SIGNATURE",
      0x21: "ENCRYPTION_INFO", 0x2c: "ENCRYPTION_INFO_64", 0x32: "BUILD_VERSION",
      0x80000018: "LOAD_WEAK_DYLIB", 0x8000001c: "RPATH", 0x8000001f: "REEXPORT_DYLIB",
      0x80000022: "DYLD_INFO_ONLY", 0x80000028: "MAIN", 0x24: "VERSION_MIN_MACOSX",
      0x25: "VERSION_MIN_IPHONEOS", 0x26: "FUNCTION_STARTS", 0x2a: "SOURCE_VERSION",
      0x80000033: "DYLD_EXPORTS_TRIE", 0x80000034: "DYLD_CHAINED_FIXUPS"}
FLAG_PIE = 0x200000


def cs(b):
    return b.split(b"\0")[0].decode("utf-8", "replace")


def ver(v):
    return "%d.%d.%d" % (v >> 16, (v >> 8) & 0xff, v & 0xff)


def parse_thin(data, base):
    m = data[base:base + 4]
    if m in (b"\xfe\xed\xfa\xce", b"\xfe\xed\xfa\xcf"):
        en = ">"
    elif m in (b"\xce\xfa\xed\xfe", b"\xcf\xfa\xed\xfe"):
        en = "<"
    else:
        die("not a Mach-O image at offset 0x%x" % base)
    is64 = m[3] == 0xcf if en == ">" else m[0] == 0xcf
    cpu, _sub, ft, ncmds, _sz, flags = struct.unpack_from(en + "iiIIII", data, base + 4)
    cpu &= 0xffffffff
    o = base + (32 if is64 else 28)
    info = {"bits": 64 if is64 else 32, "endian": "big" if en == ">" else "little",
            "cpu": CPUS.get(cpu, hex(cpu)), "filetype": FTYPES.get(ft, str(ft)),
            "flags": flags, "commands": [], "segments": [], "dylibs": [], "rpaths": [],
            "uuid": None, "platform": None, "entry_offset": None, "encrypted": None, "signed": False}
    for _ in range(min(ncmds, 4096)):
        cmd, size = struct.unpack_from(en + "II", data, o)
        if size < 8:
            break
        info["commands"].append(LC.get(cmd, hex(cmd)))
        if cmd in (0x1, 0x19):
            if cmd == 0x19:
                nm, va, vs, fo, fs, _mp, ip, ns, _fl = struct.unpack_from(en + "16sQQQQiiII", data, o + 8)
                so, ssz, fmt = o + 72, 80, "16s16sQQIIIIIIII"
            else:
                nm, va, vs, fo, fs, _mp, ip, ns, _fl = struct.unpack_from(en + "16sIIIIiiII", data, o + 8)
                so, ssz, fmt = o + 56, 68, "16s16sIIIIIIIII"
            seg = {"name": cs(nm), "vmaddr": va, "vmsize": vs, "fileoff": fo, "filesize": fs,
                   "prot": ("r" if ip & 1 else "-") + ("w" if ip & 2 else "-") + ("x" if ip & 4 else "-"),
                   "sections": []}
            for i in range(ns):
                t = struct.unpack_from(en + fmt, data, so + i * ssz)
                seg["sections"].append({"name": cs(t[0]), "addr": t[2], "size": t[3], "offset": t[4]})
            info["segments"].append(seg)
        elif cmd in (0xc, 0xd, 0x80000018, 0x8000001f):
            no, _ts, cur, _cmp = struct.unpack_from(en + "IIII", data, o + 8)
            end = data.find(b"\0", o + no)
            info["dylibs"].append({"kind": LC[cmd], "name": data[o + no:end].decode("utf-8", "replace"),
                                   "version": ver(cur)})
        elif cmd == 0x8000001c:
            no = struct.unpack_from(en + "I", data, o + 8)[0]
            info["rpaths"].append(data[o + no:data.find(b"\0", o + no)].decode("utf-8", "replace"))
        elif cmd == 0x1b:
            info["uuid"] = str(uuid.UUID(bytes=data[o + 8:o + 24])).upper()
        elif cmd == 0x80000028:
            info["entry_offset"] = struct.unpack_from(en + "Q", data, o + 8)[0]
        elif cmd == 0x1d:
            info["signed"] = True
        elif cmd in (0x21, 0x2c):
            info["encrypted"] = struct.unpack_from(en + "I", data, o + 16)[0] != 0
        elif cmd == 0x32:
            info["platform"] = PLATFORMS.get(struct.unpack_from(en + "I", data, o + 8)[0], "?")
        o += size
    info["checks"] = {"PIE": bool(flags & FLAG_PIE), "signed": info["signed"],
                      "encrypted": bool(info["encrypted"]), "has_rpath": bool(info["rpaths"])}
    return info


def parse(data, want_arch=None):
    m = data[:4]
    if m in (b"\xca\xfe\xba\xbe", b"\xca\xfe\xba\xbf"):
        n = struct.unpack_from(">I", data, 4)[0]
        if n > 64:
            die("looks like a Java class file, not a Mach-O")
        wide = m[3] == 0xbf
        out = []
        for i in range(n):
            if wide:
                cpu, _s, off, size, _al, _r = struct.unpack_from(">iiQQII", data, 8 + 32 * i)
            else:
                cpu, _s, off, size, _al = struct.unpack_from(">iiIII", data, 8 + 20 * i)
            name = CPUS.get(cpu & 0xffffffff, hex(cpu & 0xffffffff))
            if want_arch and want_arch.lower() != name.lower():
                continue
            img = parse_thin(data, off)
            img["offset"], img["size"] = off, size
            out.append(img)
        return {"universal": True, "images": out}
    return {"universal": False, "images": [parse_thin(data, 0)]}


def main():
    p = Parser("machoinfo", "Inspect Mach-O / universal binaries: header, segments, libs, checks.", [
        "machoinfo App",
        "machoinfo App -d                # linked dylibs",
        "machoinfo App -S -l             # segments/sections + load commands",
        "machoinfo Fat -A arm64 -c       # one slice of a universal binary",
        "machoinfo App -a --json",
    ])
    p.add_argument("file", help="Mach-O file path")
    p.add_argument("-H", "--header", action="store_true", help="show header (default)")
    p.add_argument("-l", "--commands", action="store_true", help="list load commands")
    p.add_argument("-S", "--segments", action="store_true", help="list segments and sections")
    p.add_argument("-d", "--dylibs", action="store_true", help="list linked libraries and rpaths")
    p.add_argument("-c", "--checks", action="store_true", help="PIE / signed / encrypted / rpath")
    p.add_argument("-A", "--arch", metavar="NAME", help="select architecture in a fat file (e.g. arm64)")
    p.add_argument("-a", "--all", action="store_true", help="show everything")
    p.add_argument("--json", action="store_true", help="JSON output")
    a = p.parse_args()

    try:
        with open(a.file, "rb") as f:
            data = f.read()
    except OSError as e:
        die(str(e))
    try:
        res = parse(data, a.arch)
    except (struct.error, ValueError):
        die("truncated or malformed Mach-O")
    if not res["images"]:
        die("architecture not found in file")
    if a.json:
        print(json.dumps(res, indent=2))
        return
    if not any((a.header, a.commands, a.segments, a.dylibs, a.checks, a.all)):
        a.header = True
    if res["universal"]:
        print("Universal binary: %s" % ", ".join(i["cpu"] for i in res["images"]))
    for img in res["images"]:
        print("\n=== %s (%d-bit) ===" % (img["cpu"], img["bits"]))
        if a.header or a.all:
            print("Type     : %s" % img["filetype"])
            print("Endian   : %s" % img["endian"])
            print("Platform : %s" % (img["platform"] or "n/a"))
            print("UUID     : %s" % (img["uuid"] or "n/a"))
            if img["entry_offset"] is not None:
                print("Entry off: 0x%x" % img["entry_offset"])
        if a.commands or a.all:
            print("\nLoad commands:")
            for c in img["commands"]:
                print("  " + c)
        if a.segments or a.all:
            print("\nSegments:")
            for s in img["segments"]:
                print("  %-12s %s vm=0x%x size=0x%x" % (s["name"], s["prot"], s["vmaddr"], s["vmsize"]))
                for sec in s["sections"]:
                    print("      %-18s addr=0x%x size=0x%x" % (sec["name"], sec["addr"], sec["size"]))
        if a.dylibs or a.all:
            print("\nLibraries:")
            for d in img["dylibs"]:
                print("  %-16s %s (%s)" % (d["kind"], d["name"], d["version"]))
            for r in img["rpaths"]:
                print("  RPATH            %s" % r)
        if a.checks or a.all:
            print("\nChecks:")
            for k, v in img["checks"].items():
                print("  %-10s %s" % (k, "yes" if v else "no"))


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
