#!/usr/bin/env python3
"""b64tool - encode/decode Base64/Base32/Base16/Ascii85, and hunt for Base64 blobs inside files."""
import base64
import binascii
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die, read_input

SIGS = [(b"PK\x03\x04", "zip/apk/jar"), (b"\x7fELF", "elf"), (b"\x89PNG", "png"), (b"\xff\xd8\xff", "jpeg"),
        (b"\x1f\x8b", "gzip"), (b"dex\n", "dex"), (b"%PDF", "pdf"), (b"SQLite format 3", "sqlite"),
        (b"MZ", "pe"), (b"<?xml", "xml"), (b"-----BEGIN", "pem"), (b"\x30\x82", "der/asn1"),
        (b"\x03\x00\x08\x00", "android-binary-xml")]


def text_ratio(b):
    if not b:
        return 0.0
    return sum(1 for c in b if 32 <= c < 127 or c in (9, 10, 13)) / len(b)


def guess(b):
    for sig, name in SIGS:
        if b.startswith(sig):
            return name
    if text_ratio(b) >= 0.9 and len(b) >= 4:
        s = b.strip()
        if s[:1] in (b"{", b"[") and s[-1:] in (b"}", b"]"):
            try:
                json.loads(b.decode("utf-8"))
                return "json"
            except Exception:
                pass
        return "text"
    return "binary"


def fix_pad(s, n):
    return s + b"=" * (-len(s) % n)


def decode(data, fmt, lenient, adobe):
    s = re.sub(rb"\s+", b"", data)
    try:
        if fmt == "b64":
            if b"-" in s or b"_" in s:
                return base64.urlsafe_b64decode(fix_pad(s, 4))
            return base64.b64decode(fix_pad(s, 4), validate=not lenient)
        if fmt == "b64url":
            return base64.urlsafe_b64decode(fix_pad(s, 4))
        if fmt == "b32":
            return base64.b32decode(fix_pad(s, 8), casefold=True)
        if fmt == "hex":
            return binascii.unhexlify(re.sub(rb"(?i)0x|[^0-9a-f]", b"", s) if lenient else s)
        if fmt == "a85":
            return base64.a85decode(data.strip(), adobe=adobe)
    except (binascii.Error, ValueError) as e:
        die("decode failed: %s (try --lenient)" % e)


def encode(data, fmt, adobe):
    if fmt == "b64":
        return base64.b64encode(data)
    if fmt == "b64url":
        return base64.urlsafe_b64encode(data)
    if fmt == "b32":
        return base64.b32encode(data)
    if fmt == "hex":
        return binascii.hexlify(data)
    return base64.a85encode(data, adobe=adobe)


def wrap(b, n):
    if n <= 0:
        return b
    return b"\n".join(b[i:i + n] for i in range(0, len(b), n))


def find_blobs(data, minchars, urlsafe):
    pats = [rb"(?:[A-Za-z0-9+/]{4}){%d,}(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?" % max(1, minchars // 4)]
    if urlsafe:
        pats.append(rb"[A-Za-z0-9_-]{%d,}" % max(minchars, 32))
    out, seen = [], set()
    for pat in pats:
        for m in re.finditer(pat, data):
            if m.start() in seen:
                continue
            raw = m.group()
            if pat is not pats[0] and not (b"-" in raw or b"_" in raw):
                continue
            try:
                dec = base64.urlsafe_b64decode(fix_pad(raw, 4)) if (b"-" in raw or b"_" in raw) \
                    else base64.b64decode(fix_pad(raw, 4))
            except (binascii.Error, ValueError):
                continue
            seen.add(m.start())
            out.append((m.start(), len(raw), dec))
    out.sort()
    return out


def main():
    p = Parser("b64tool", "Base-N encoder/decoder plus a finder for Base64 blobs hidden in files.", [
        "b64tool -s 'hello world'                  # encode a string",
        "b64tool -d -s aGVsbG8gd29ybGQ=            # decode a string",
        "b64tool -d blob.txt -o out.bin            # decode a file",
        "echo 3q2+7w== | b64tool -d - -f b64 --force",
        "b64tool secret.bin -w 76                  # encode with line wrapping",
        "b64tool --find classes.dex -n 40          # hunt embedded Base64",
        "b64tool --find app.bin -x blobs/ --bin-only",
    ])
    p.add_argument("file", nargs="?", help="input file, or - for stdin (omit when using -s)")
    p.add_argument("-s", "--string", help="use this text as input instead of a file")
    p.add_argument("-d", "--decode", action="store_true", help="decode instead of encode")
    p.add_argument("-f", "--format", choices=["b64", "b64url", "b32", "hex", "a85"], default="b64",
                   help="encoding (default b64; b64 decode auto-detects URL-safe)")
    p.add_argument("-w", "--wrap", type=int, default=0, help="wrap encoded output at N columns (0 = no wrap)")
    p.add_argument("-o", "--out", help="write output to this file")
    p.add_argument("--lenient", action="store_true", help="ignore invalid characters when decoding")
    p.add_argument("--adobe", action="store_true", help="Ascii85: use Adobe <~ ~> framing")
    p.add_argument("--force", action="store_true", help="allow printing binary data to the terminal")
    p.add_argument("--no-newline", action="store_true", help="no trailing newline when encoding")
    p.add_argument("--find", action="store_true", help="scan the input for Base64 blobs and decode them")
    p.add_argument("-n", "--min", type=int, default=24, help="min Base64 chars for --find (default 24)")
    p.add_argument("-u", "--urlsafe", action="store_true", help="--find: also look for URL-safe Base64")
    p.add_argument("--all", action="store_true", help="--find: keep blobs even if decoded data looks like junk")
    p.add_argument("--text-only", action="store_true", help="--find: only blobs that decode to text")
    p.add_argument("--bin-only", action="store_true", help="--find: only blobs that decode to binary/known files")
    p.add_argument("-x", "--extract", metavar="DIR", help="--find: save decoded blobs into DIR")
    p.add_argument("--json", action="store_true", help="--find: JSON output")
    a = p.parse_args()

    if a.string is not None:
        data = a.string.encode()
    elif a.file:
        try:
            data = read_input(a.file)
        except OSError as e:
            die(str(e))
    else:
        p.error("give a file, '-' for stdin, or -s TEXT")

    if a.find:
        rows = []
        for off, ln, dec in find_blobs(data, a.min, a.urlsafe):
            kind = guess(dec)
            if not a.all and kind == "binary":
                continue
            if a.text_only and kind not in ("text", "json", "xml", "pem"):
                continue
            if a.bin_only and kind in ("text", "json", "xml", "pem"):
                continue
            rows.append({"offset": off, "chars": ln, "bytes": len(dec), "type": kind, "data": dec})
        if a.extract:
            os.makedirs(a.extract, exist_ok=True)
            for r in rows:
                name = os.path.join(a.extract, "b64_%08x_%s.bin" % (r["offset"], re.sub(r"\W", "_", r["type"])))
                with open(name, "wb") as f:
                    f.write(r["data"])
                r["saved"] = name
        if a.json:
            print(json.dumps([{k: v for k, v in r.items() if k != "data"} for r in rows], indent=2))
            return
        for r in rows:
            prev = ""
            if r["type"] in ("text", "json", "xml", "pem"):
                prev = "  " + repr(r["data"][:50].decode("utf-8", "replace"))
            print("0x%08x  %6d chars -> %6d bytes  %-18s%s%s" % (
                r["offset"], r["chars"], r["bytes"], r["type"], prev,
                ("  -> " + r["saved"]) if "saved" in r else ""))
        print("%d blob(s)" % len(rows), file=sys.stderr)
        return

    res = decode(data, a.format, a.lenient, a.adobe) if a.decode else encode(data, a.format, a.adobe)
    if not a.decode:
        res = wrap(res, a.wrap)
        if not a.no_newline:
            res += b"\n"
    if a.out:
        with open(a.out, "wb") as f:
            f.write(res)
        print("wrote %d bytes to %s" % (len(res), a.out), file=sys.stderr)
        return
    if a.decode and sys.stdout.isatty() and text_ratio(res) < 0.9 and not a.force:
        die("decoded data is binary (%d bytes, %s); use -o FILE or --force" % (len(res), guess(res)))
    sys.stdout.buffer.write(res)
    sys.stdout.buffer.flush()


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
