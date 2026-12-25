#!/usr/bin/env python3
"""symlist - list ELF symbols (imports/exports/static), with Android JNI decoding."""
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die
from elfx import ELF, ELFError


def jni_decode(name):
    """Java_com_example_Foo_bar -> com.example.Foo.bar (JNI name mangling rules)."""
    if not name.startswith("Java_"):
        return None
    s, out, i = name[5:], [], 0
    while i < len(s):
        c = s[i]
        if c == "_":
            nx = s[i + 1:i + 2]
            if nx == "1":
                out.append("_")
                i += 2
            elif nx == "2":
                out.append(";")
                i += 2
            elif nx == "3":
                out.append("[")
                i += 2
            elif nx == "0" and re.fullmatch(r"[0-9a-fA-F]{4}", s[i + 2:i + 6]):
                out.append(chr(int(s[i + 2:i + 6], 16)))
                i += 6
            else:
                out.append("/")
                i += 1
        else:
            out.append(c)
            i += 1
    r, sig = "".join(out), ""
    if "//" in r:
        r, sig = r.split("//", 1)
    parts = r.split("/")
    res = ".".join(parts[:-1]) + "." + parts[-1] if len(parts) > 1 else r
    if sig:
        res += "  [overload: %s]" % sig
    return res


def demangle(names):
    exe = shutil.which("c++filt")
    if not exe:
        sys.stderr.write("note: c++filt not found (pkg install binutils); names left mangled\n")
        return names
    try:
        out = subprocess.run([exe], input="\n".join(names), universal_newlines=True,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=60).stdout.split("\n")
        return out[:len(names)] if len(out) >= len(names) else names
    except Exception:
        return names


def main():
    p = Parser("symlist", "List ELF symbols: imports, exports, static; JNI-aware; works without section headers.", [
        "symlist libfoo.so                    # all symbols",
        "symlist libfoo.so -u                 # imported (undefined) symbols",
        "symlist libfoo.so -x -t FUNC         # exported/defined functions",
        "symlist libfoo.so --jni              # JNI entry points -> Java names",
        "symlist libfoo.so -g '^SSL_' -S      # regex filter, show section",
        "symlist libfoo.so -d --sort size -r  # dynamic only, biggest first",
        "symlist libfoo.so -C                 # demangle C++ names (needs c++filt)",
    ])
    p.add_argument("file", help="ELF file (.so, executable, object)")
    p.add_argument("-d", "--dynamic", action="store_true", help="only .dynsym (dynamic) symbols")
    p.add_argument("-s", "--static", action="store_true", help="only .symtab (static) symbols")
    p.add_argument("-t", "--type", metavar="T[,T]", help="filter by type: FUNC,OBJECT,NOTYPE,TLS,IFUNC,...")
    p.add_argument("-b", "--bind", metavar="B[,B]", help="filter by binding: GLOBAL,LOCAL,WEAK")
    p.add_argument("-u", "--undefined", action="store_true", help="only undefined symbols (imports)")
    p.add_argument("-x", "--defined", action="store_true", help="only defined symbols (exports/definitions)")
    p.add_argument("-g", "--grep", metavar="REGEX", help="filter names by regex")
    p.add_argument("-i", "--ignore-case", action="store_true", help="case-insensitive --grep")
    p.add_argument("-v", "--invert", action="store_true", help="invert --grep")
    p.add_argument("--jni", action="store_true", help="only JNI symbols (Java_*, JNI_OnLoad) with decoded Java names")
    p.add_argument("-m", "--min-size", type=int, default=0, help="only symbols with size >= N")
    p.add_argument("-S", "--section", action="store_true", help="show the section each symbol lives in")
    p.add_argument("-C", "--demangle", action="store_true", help="demangle C++ names via c++filt")
    p.add_argument("--dedupe", action="store_true", help="drop duplicates present in both tables")
    p.add_argument("--sort", choices=["name", "addr", "size"], default=None, help="sort order (default: table order)")
    p.add_argument("-r", "--reverse", action="store_true", help="reverse sort order")
    p.add_argument("-c", "--count", action="store_true", help="print only the number of matches")
    p.add_argument("--json", action="store_true", help="JSON output")
    a = p.parse_args()

    try:
        with open(a.file, "rb") as f:
            elf = ELF(f.read())
    except (OSError, ELFError) as e:
        die(str(e))
    syms = elf.symbols()
    if not syms:
        die("no symbols found (stripped, or no dynamic symbol table)")

    if a.dynamic and not a.static:
        syms = [s for s in syms if s["scope"] == "dyn"]
    elif a.static and not a.dynamic:
        syms = [s for s in syms if s["scope"] == "static"]
    if a.type:
        want = set(x.strip().upper() for x in a.type.split(","))
        syms = [s for s in syms if s["type"] in want]
    if a.bind:
        want = set(x.strip().upper() for x in a.bind.split(","))
        syms = [s for s in syms if s["bind"] in want]
    if a.undefined:
        syms = [s for s in syms if s["shndx"] == 0]
    if a.defined:
        syms = [s for s in syms if s["shndx"] != 0]
    if a.jni:
        syms = [s for s in syms if s["name"].startswith("Java_") or s["name"] in ("JNI_OnLoad", "JNI_OnUnload")]
    if a.min_size:
        syms = [s for s in syms if s["size"] >= a.min_size]
    if a.grep:
        try:
            rx = re.compile(a.grep, re.I if a.ignore_case else 0)
        except re.error as e:
            die("bad regex: %s" % e)
        syms = [s for s in syms if bool(rx.search(s["name"])) != a.invert]
    if a.dedupe:
        seen, out = set(), []
        for s in syms:
            k = (s["name"], s["value"], s["shndx"])
            if k not in seen:
                seen.add(k)
                out.append(s)
        syms = out
    if a.sort:
        key = {"name": lambda s: s["name"], "addr": lambda s: s["value"], "size": lambda s: s["size"]}[a.sort]
        syms.sort(key=key, reverse=a.reverse)
    elif a.reverse:
        syms.reverse()

    if a.count:
        print(len(syms))
        return
    for s in syms:
        s["section"] = elf.sym_section(s["shndx"])
        s["java"] = jni_decode(s["name"])
    if a.demangle:
        for s, d in zip(syms, demangle([s["name"] for s in syms])):
            s["demangled"] = d
    if a.json:
        print(json.dumps(syms, indent=2))
        return
    w = 16 if elf.is64 else 8
    for s in syms:
        line = "%0*x %6d %-7s %-6s %-6s " % (w, s["value"], s["size"], s["type"], s["bind"], s["scope"])
        if a.section:
            line += "%-14s " % s["section"]
        line += s.get("demangled", s["name"])
        if s["java"] and (a.jni or True):
            line += "   -> %s" % s["java"]
        print(line)
    print("%d symbol(s)" % len(syms), file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
