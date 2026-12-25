#!/usr/bin/env python3
"""xorscan - find and decode single-byte XOR/ADD/SUB/ROL/ROR obfuscated data in binaries."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die, num

BUILTIN = [
    rb"https?://[\x21-\x7e]{4,}",
    rb"[A-Za-z]:\\[\x20-\x7e]{3,}",
    rb"/(?:system|data|sdcard|storage|proc|dev|vendor)/[\x21-\x7e]{3,}",
    rb"\b(?:android|java|javax|kernel32|user32|ntdll|libc)[\x21-\x7e]{2,}",
    rb"[\w.-]{2,}\.(?:dll|so|exe|apk|dex|jar|sh|bin)\b",
    rb"(?:password|passwd|secret|token|api[_-]?key)[\x20-\x7e]{0,40}",
    rb"This program cannot be run",
    rb"\x7fELF[\x01\x02][\x01\x02]\x01",
    rb"dex\n0\d\d\x00",
    rb"PK\x03\x04",
    rb"\x89PNG\r\n\x1a\n",
]
MODES = ("xor", "add", "sub", "rol", "ror")


def make_table(mode, k):
    if mode == "xor":
        t = [b ^ k for b in range(256)]
    elif mode == "add":
        t = [(b + k) & 255 for b in range(256)]
    elif mode == "sub":
        t = [(b - k) & 255 for b in range(256)]
    elif mode == "rol":
        t = [((b << k) | (b >> (8 - k))) & 255 for b in range(256)]
    else:
        t = [((b >> k) | (b << (8 - k))) & 255 for b in range(256)]
    return bytes(t)


def keyrange(mode):
    return range(1, 8) if mode in ("rol", "ror") else range(1, 256)


def clean(b, limit=70):
    return "".join(chr(c) if 32 <= c < 127 else "." for c in b[:limit])


def repeat_xor(data, key):
    n = len(data)
    kk = (key * (n // len(key) + 1))[:n]
    return (int.from_bytes(data, "big") ^ int.from_bytes(kk, "big")).to_bytes(n, "big")


def main():
    p = Parser("xorscan", "Find hidden XOR/ADD/SUB/ROL/ROR-encoded strings and payloads; decode with a key.", [
        "xorscan sample.bin                      # try all 255 single-byte XOR keys",
        "xorscan sample.bin -g 'http|\\.php' -i   # custom regex (case-insensitive)",
        "xorscan sample.bin -m add --top 5",
        "xorscan sample.bin -k 0x5a -n 8         # decode with key, print strings",
        "xorscan sample.bin -k 0x5a -o out.bin   # write decoded bytes",
        "xorscan sample.bin -K 1a2b3c -o out.bin # repeating multi-byte XOR key",
    ])
    p.add_argument("file", help="input file")
    p.add_argument("-m", "--mode", choices=MODES, default="xor", help="byte transform to try (default xor)")
    p.add_argument("-g", "--grep", metavar="REGEX", help="custom regex instead of the built-in indicators")
    p.add_argument("-i", "--ignore-case", action="store_true", help="case-insensitive custom regex")
    p.add_argument("-t", "--top", type=int, default=10, help="show the best N keys (default 10)")
    p.add_argument("-l", "--list", action="store_true", help="list every hit for reported keys")
    p.add_argument("-k", "--key", metavar="K[,K...]", help="decode mode: apply these key(s) (0x.. or decimal)")
    p.add_argument("-K", "--key-hex", metavar="HEX", help="decode mode: repeating multi-byte XOR key")
    p.add_argument("-n", "--min", type=int, default=6, help="min string length in decode mode (default 6)")
    p.add_argument("-o", "--out", help="decode mode: write decoded bytes to this file")
    p.add_argument("--offset", type=num, default=0, help="start offset in the file")
    p.add_argument("--length", type=num, default=None, help="bytes to analyze")
    p.add_argument("--max-mb", type=int, default=64, help="refuse inputs larger than this (default 64)")
    p.add_argument("--json", action="store_true", help="JSON output (scan mode)")
    a = p.parse_args()

    try:
        sz = os.path.getsize(a.file)
        if (sz if a.length is None else a.length) > a.max_mb * 1024 * 1024:
            die("input larger than %d MB; use --offset/--length or --max-mb" % a.max_mb)
        with open(a.file, "rb") as f:
            f.seek(a.offset)
            data = f.read(a.length if a.length is not None else -1)
    except OSError as e:
        die(str(e))

    # ---- decode mode
    if a.key or a.key_hex:
        if a.key_hex:
            try:
                kb = bytes.fromhex(a.key_hex)
            except ValueError:
                die("--key-hex must be valid hex")
            if not kb:
                die("empty key")
            results = [("repeat-xor:" + a.key_hex, repeat_xor(data, kb))]
        else:
            results = []
            for ks in a.key.split(","):
                k = int(ks, 0)
                if not 0 <= k <= 255:
                    die("key must be 0-255")
                if a.mode in ("rol", "ror"):
                    k %= 8
                results.append(("%s:0x%02x" % (a.mode, k), data.translate(make_table(a.mode, k))))
        for label, dec in results:
            if a.out:
                path = a.out if len(results) == 1 else "%s.%s" % (a.out, label.replace(":", "_"))
                with open(path, "wb") as f:
                    f.write(dec)
                print("%s -> %s (%d bytes)" % (label, path, len(dec)))
            else:
                print("# %s" % label)
                for m in re.finditer(rb"[\x20-\x7e\t]{%d,}" % a.min, dec):
                    print("0x%08x  %s" % (a.offset + m.start(), m.group().decode("ascii")))
        return

    # ---- scan mode
    try:
        flags = re.I if (a.ignore_case or not a.grep) else 0
        rx = re.compile(a.grep.encode() if a.grep else b"|".join(b"(?:" + x + b")" for x in BUILTIN), flags)
    except re.error as e:
        die("bad regex: %s" % e)
    baseline = set(m.start() for m in rx.finditer(data))
    found = []
    for k in keyrange(a.mode):
        dec = data.translate(make_table(a.mode, k))
        hits = [(m.start(), m.group()) for m in rx.finditer(dec) if m.start() not in baseline]
        if hits:
            found.append((k, hits))
    found.sort(key=lambda kv: -len(kv[1]))
    found = found[:a.top]

    if a.json:
        print(json.dumps([{"mode": a.mode, "key": k, "hits": len(h),
                           "samples": [{"offset": a.offset + o, "text": clean(t, 120)} for o, t in (h if a.list else h[:3])]}
                          for k, h in found], indent=2))
        return
    if not found:
        print("no %s-encoded indicators found (try -g REGEX or another -m mode)" % a.mode)
        return
    for k, hits in found:
        print("key 0x%02x (%3d)  hits=%d" % (k, k, len(hits)))
        for o, t in (hits if a.list else hits[:3]):
            print("    0x%08x  %s" % (a.offset + o, clean(t)))
        if not a.list and len(hits) > 3:
            print("    ... %d more (use -l)" % (len(hits) - 3))
    print("\nnext: xorscan %s -k 0x%02x -m %s -n 8   (or -o out.bin to save)" % (a.file, found[0][0], a.mode))


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
