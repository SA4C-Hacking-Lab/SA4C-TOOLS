#!/usr/bin/env python3
"""dexinfo - inspect Android DEX files (or every classes*.dex inside an APK)."""
import hashlib
import json
import os
import re
import struct
import sys
import zipfile
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die


def uleb(d, p):
    r = s = 0
    while True:
        b = d[p]
        p += 1
        r |= (b & 0x7f) << s
        if not b & 0x80:
            return r, p
        s += 7


def parse(d):
    if d[:4] != b"dex\n" or len(d) < 112:
        die("not a DEX file")
    ver = d[4:7].decode("ascii", "replace")
    chk, = struct.unpack_from("<I", d, 8)
    sha = d[12:32].hex()
    (fsize, hsize, endian, _ls, _lo, _mo, sid_n, sid_o, tid_n, tid_o, pid_n, pid_o,
     fid_n, fid_o, mid_n, mid_o, cd_n, cd_o, _dsz, _do) = struct.unpack_from("<20I", d, 32)

    def string(i):
        off, = struct.unpack_from("<I", d, sid_o + 4 * i)
        _n, p = uleb(d, off)
        e = d.find(b"\0", p)
        return d[p:e].decode("utf-8", "replace")

    def typename(i):
        idx, = struct.unpack_from("<I", d, tid_o + 4 * i)
        return string(idx)

    info = {"version": ver, "file_size": fsize, "header_size": hsize,
            "checksum": "0x%08x" % chk, "checksum_ok": (zlib.adler32(d[12:]) & 0xffffffff) == chk,
            "sha1": sha, "sha1_ok": hashlib.sha1(d[32:]).hexdigest() == sha,
            "counts": {"strings": sid_n, "types": tid_n, "protos": pid_n, "fields": fid_n,
                       "methods": mid_n, "classes": cd_n}}
    return info, string, typename, (mid_n, mid_o, cd_n, cd_o)


def load_dex_files(path):
    with open(path, "rb") as f:
        head = f.read(4)
    if head[:2] == b"PK":
        z = zipfile.ZipFile(path)
        out = [(n, z.read(n)) for n in sorted(z.namelist()) if re.fullmatch(r"classes\d*\.dex", n)]
        if not out:
            die("no classes*.dex in archive")
        return out
    with open(path, "rb") as f:
        return [(os.path.basename(path), f.read())]


def pretty(desc):
    """Lcom/foo/Bar; -> com.foo.Bar"""
    if desc.startswith("L") and desc.endswith(";"):
        return desc[1:-1].replace("/", ".")
    return desc


def main():
    p = Parser("dexinfo", "Inspect DEX files (or all classes*.dex in an APK): header, classes, methods, strings.", [
        "dexinfo classes.dex",
        "dexinfo app.apk -c -g 'com\\.example'     # classes matching regex",
        "dexinfo classes.dex -m -g onCreate        # methods by name",
        "dexinfo classes.dex -s -n 8               # strings, min length 8",
        "dexinfo app.apk -a --json",
    ])
    p.add_argument("file", help="DEX file or APK path")
    p.add_argument("-H", "--header", action="store_true", help="show header and integrity checks (default)")
    p.add_argument("-c", "--classes", action="store_true", help="list classes (with superclass)")
    p.add_argument("-m", "--methods", action="store_true", help="list methods as Class->name")
    p.add_argument("-s", "--strings", action="store_true", help="list string table")
    p.add_argument("-n", "--min", type=int, default=1, help="minimum string length for -s (default 1)")
    p.add_argument("-g", "--grep", metavar="REGEX", help="filter classes/methods/strings by regex")
    p.add_argument("-i", "--ignore-case", action="store_true", help="case-insensitive --grep")
    p.add_argument("-a", "--all", action="store_true", help="show everything")
    p.add_argument("--json", action="store_true", help="JSON output (header + classes)")
    a = p.parse_args()

    flags = re.I if a.ignore_case else 0
    try:
        rx = re.compile(a.grep, flags) if a.grep else None
    except re.error as e:
        die("bad regex: %s" % e)
    ok = lambda s: rx is None or rx.search(s)
    if not any((a.header, a.classes, a.methods, a.strings, a.all, a.json)):
        a.header = True

    result = []
    for name, d in load_dex_files(a.file):
        try:
            info, string, typename, (mid_n, mid_o, cd_n, cd_o) = parse(d)
        except (struct.error, IndexError):
            die("%s: truncated or malformed DEX" % name)
        classes = []
        for i in range(cd_n):
            cidx, acc, sup, _if, _src = struct.unpack_from("<IIIII", d, cd_o + 32 * i)
            classes.append({"class": pretty(typename(cidx)), "access": "0x%x" % acc,
                            "super": pretty(typename(sup)) if sup != 0xFFFFFFFF else None})
        if a.json:
            info["file"] = name
            info["class_list"] = classes
            result.append(info)
            continue
        print("\n##### %s #####" % name)
        if a.header or a.all:
            print("Version  : %s" % info["version"])
            print("Size     : %d bytes" % info["file_size"])
            print("Adler32  : %s (%s)" % (info["checksum"], "ok" if info["checksum_ok"] else "MISMATCH"))
            print("SHA-1    : %s (%s)" % (info["sha1"], "ok" if info["sha1_ok"] else "MISMATCH"))
            print("Counts   : " + ", ".join("%s=%d" % kv for kv in info["counts"].items()))
        if a.classes or a.all:
            print("\nClasses:")
            for c in classes:
                line = "%s  extends %s" % (c["class"], c["super"])
                if ok(line):
                    print("  " + line)
        if a.methods or a.all:
            print("\nMethods:")
            for i in range(mid_n):
                cidx, _pidx, nidx = struct.unpack_from("<HHI", d, mid_o + 8 * i)
                line = "%s->%s" % (pretty(typename(cidx)), string(nidx))
                if ok(line):
                    print("  " + line)
        if a.strings or a.all:
            print("\nStrings:")
            for i in range(info["counts"]["strings"]):
                s = string(i)
                if len(s) >= a.min and ok(s):
                    print("  " + s)
    if a.json:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
