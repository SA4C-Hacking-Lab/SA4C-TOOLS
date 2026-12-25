#!/usr/bin/env python3
"""hashall - compute, verify and compare file hashes (MD5/SHA/BLAKE2/CRC32 and more)."""
import hashlib
import json
import os
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die, paint, use_color

HASHLIB = ["md5", "sha1", "sha224", "sha256", "sha384", "sha512", "sha3_256", "sha3_512",
           "blake2b", "blake2s"]
EXTRA = ["crc32", "adler32"]
HASHLIB = [h for h in HASHLIB if h in hashlib.algorithms_available]
ALL = HASHLIB + EXTRA
LEN2ALGO = {8: "crc32", 32: "md5", 40: "sha1", 64: "sha256", 96: "sha384", 128: "sha512"}


class Crc:
    def __init__(self, fn, init):
        self.fn, self.v = fn, init

    def update(self, b):
        self.v = self.fn(b, self.v)

    def hexdigest(self):
        return "%08x" % (self.v & 0xffffffff)


def make(algo):
    if algo == "crc32":
        return Crc(zlib.crc32, 0)
    if algo == "adler32":
        return Crc(zlib.adler32, 1)
    return hashlib.new(algo)


def hash_file(path, algos, chunk):
    hs = {a: make(a) for a in algos}
    f = sys.stdin.buffer if path == "-" else open(path, "rb")
    try:
        while True:
            b = f.read(chunk)
            if not b:
                break
            for h in hs.values():
                h.update(b)
    finally:
        if f is not sys.stdin.buffer:
            f.close()
    return {a: h.hexdigest() for a, h in hs.items()}


def gather(paths, recursive):
    for p in paths:
        if p != "-" and os.path.isdir(p):
            if not recursive:
                sys.stderr.write("skip directory (use -r): %s\n" % p)
                continue
            for root, _, files in os.walk(p):
                for fn in sorted(files):
                    yield os.path.join(root, fn)
        else:
            yield p


def main():
    p = Parser("hashall", "Hash files with many algorithms; verify or compare them.", [
        "hashall file.bin                       # sha256 by default",
        "hashall file.bin -a md5,sha1,crc32",
        "hashall -A file.bin                    # every algorithm",
        "hashall -r ./dir -a sha256 --sums > SHA256SUMS",
        "hashall -C SHA256SUMS                  # verify a sums file",
        "hashall file.iso --verify 3a7bd3e2...  # check one expected hash",
        "hashall --compare a.bin b.bin",
    ])
    p.add_argument("files", nargs="*", help="files or directories ('-' = stdin)")
    p.add_argument("-a", "--algo", default="sha256", help="comma list of algorithms (default sha256)")
    p.add_argument("-A", "--all-algos", action="store_true", help="use every supported algorithm")
    p.add_argument("-l", "--list-algos", action="store_true", help="list supported algorithms and exit")
    p.add_argument("-r", "--recursive", action="store_true", help="recurse into directories")
    p.add_argument("--upper", action="store_true", help="uppercase hex output")
    p.add_argument("--sums", action="store_true", help="coreutils-style 'hash  path' lines (first algo only)")
    p.add_argument("-C", "--check", metavar="SUMFILE", help="verify hashes listed in a sums file")
    p.add_argument("--verify", metavar="HEX", help="verify the single file against this hash (algo guessed by length)")
    p.add_argument("--compare", action="store_true", help="compare two files by hash (equal / different)")
    p.add_argument("--chunk", type=int, default=1 << 20, help="read size in bytes (default 1 MiB)")
    p.add_argument("--json", action="store_true", help="JSON output")
    a = p.parse_args()
    color = use_color(a)

    if a.list_algos:
        print("\n".join(ALL))
        return
    algos = ALL if a.all_algos else [x.strip().lower() for x in a.algo.split(",") if x.strip()]
    for x in algos:
        if x not in ALL:
            die("unknown algorithm '%s' (see -l)" % x)

    if a.check:
        bad = ok = 0
        try:
            lines = open(a.check, encoding="utf-8", errors="replace").read().splitlines()
        except OSError as e:
            die(str(e))
        for line in lines:
            parts = line.strip().split(None, 1)
            if len(parts) != 2:
                continue
            h, path = parts[0].lower(), parts[1].lstrip("*")
            algo = LEN2ALGO.get(len(h))
            if not algo:
                print("%s: UNKNOWN HASH LENGTH" % path)
                bad += 1
                continue
            try:
                got = hash_file(path, [algo], a.chunk)[algo]
            except OSError:
                print("%s: %s" % (path, paint("MISSING", "31", color)))
                bad += 1
                continue
            if got == h:
                print("%s: %s" % (path, paint("OK", "32", color)))
                ok += 1
            else:
                print("%s: %s" % (path, paint("FAILED", "31", color)))
                bad += 1
        print("\n%d ok, %d failed" % (ok, bad), file=sys.stderr)
        sys.exit(1 if bad else 0)

    if not a.files:
        p.error("no input files given")
    files = list(gather(a.files, a.recursive))

    if a.verify:
        if len(files) != 1:
            die("--verify needs exactly one file")
        want = a.verify.lower()
        algo = LEN2ALGO.get(len(want))
        if not algo:
            die("cannot guess algorithm from hash length %d" % len(want))
        got = hash_file(files[0], [algo], a.chunk)[algo]
        match = got == want
        print("%s (%s): %s" % (files[0], algo, paint("MATCH", "32", color) if match
                               else paint("MISMATCH  got " + got, "31", color)))
        sys.exit(0 if match else 1)

    if a.compare:
        if len(files) != 2:
            die("--compare needs exactly two files")
        h1 = hash_file(files[0], ["sha256"], a.chunk)["sha256"]
        h2 = hash_file(files[1], ["sha256"], a.chunk)["sha256"]
        same = h1 == h2
        print("identical" if same else "different")
        sys.exit(0 if same else 1)

    results = []
    for f in files:
        try:
            hs = hash_file(f, algos, a.chunk)
        except OSError as e:
            sys.stderr.write("%s: %s\n" % (f, e.strerror))
            continue
        if a.upper:
            hs = {k: v.upper() for k, v in hs.items()}
        results.append({"path": f, "hashes": hs})
    if a.json:
        print(json.dumps(results, indent=2))
        return
    for r in results:
        if a.sums:
            print("%s  %s" % (r["hashes"][algos[0]], r["path"]))
        elif len(algos) == 1:
            print("%s  %s" % (r["hashes"][algos[0]], r["path"]))
        else:
            print(r["path"])
            for k, v in r["hashes"].items():
                print("  %-9s %s" % (k, v))


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
