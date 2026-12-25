#!/usr/bin/env python3
"""cryptoconst - detect well-known cryptographic constants (AES, SHA, MD5, ChaCha, CRC, curves, ...)."""
import json
import os
import re
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die, num
from elfx import ELF, ELFError

# name, kind, data, strong
#   kind "w32": list of 32-bit words (searched little- and big-endian)
#   kind "w64": list of 64-bit words (LE and BE)
#   kind "bytes": raw byte string (searched as-is)
#   kind "int": raw byte string that is a big-endian integer (searched BE and LE)
C = []


def add(name, kind, data, strong=True):
    C.append((name, kind, data, strong))


add("AES S-box", "bytes", bytes.fromhex("637c777bf26b6fc53001672bfed7ab76"))
add("AES inverse S-box", "bytes", bytes.fromhex("52096ad53036a538bf40a39e81f3d7fb"))
add("AES Te0 table (T-tables)", "w32", [0xc66363a5, 0xf87c7c84, 0xee777799, 0xf67b7b8d, 0xfff2f20d, 0xd66b6bbd, 0xde6f6fb1, 0x91c5c554])
add("SHA-256 round constants K", "w32", [0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5])
add("SHA-256 initial hash H", "w32", [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19])
add("SHA-224 initial hash H", "w32", [0xc1059ed8, 0x367cd507, 0x3070dd17, 0xf70e5939, 0xffc00b31, 0x68581511, 0x64f98fa7, 0xbefa4fa4])
add("SHA-1 initial state (5 words)", "w32", [0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476, 0xc3d2e1f0])
add("MD5 / MD4 / SHA-1 init (4 words)", "w32", [0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476])
add("SHA-1 round constants", "w32", [0x5a827999, 0x6ed9eba1, 0x8f1bbcdc, 0xca62c1d6])
add("MD5 sine table T", "w32", [0xd76aa478, 0xe8c7b756, 0x242070db, 0xc1bdceee, 0xf57c0faf, 0x4787c62a, 0xa8304613, 0xfd469501])
add("SHA-512 round constants K", "w64", [0x428a2f98d728ae22, 0x7137449123ef65cd, 0xb5c0fbcfec4d3b2f, 0xe9b5dba58189dbbc, 0x3956c25bf348b538, 0x59f111f1b605d019])
add("SHA-512 initial hash H", "w64", [0x6a09e667f3bcc908, 0xbb67ae8584caa73b, 0x3c6ef372fe94f82b, 0xa54ff53a5f1d36f1, 0x510e527fade682d1, 0x9b05688c2b3e6c1f, 0x1f83d9abfb41bd6b, 0x5be0cd19137e2179])
add("SHA-384 initial hash H", "w64", [0xcbbb9d5dc1059ed8, 0x629a292a367cd507, 0x9159015a3070dd17, 0x152fecd8f70e5939])
add("SHA-3 / Keccak round constants", "w64", [0x0000000000000001, 0x0000000000008082, 0x800000000000808a, 0x8000000080008000, 0x000000000000808b, 0x0000000080000001])
add("CRC-32 lookup table", "w32", [0x00000000, 0x77073096, 0xee0e612c, 0x990951ba, 0x076dc419, 0x706af48f, 0xe963a535, 0x9e6495a3])
add("CRC-32C (Castagnoli) table", "w32", [0x00000000, 0xf26b8303, 0xe13b70f7, 0x1350f3f4, 0xc79a971f, 0x35f1141c, 0x26a1e7e8, 0xd4ca64eb])
add("Blowfish P-array (pi digits)", "w32", [0x243f6a88, 0x85a308d3, 0x13198a2e, 0x03707344, 0xa4093822, 0x299f31d0, 0x082efa98, 0xec4e6c89])
add("Blowfish S-box 0", "w32", [0xd1310ba6, 0x98dfb5ac, 0x2ffd72db, 0xd01adfb7])
add("SM3 initial vector", "w32", [0x7380166f, 0x4914b2b9, 0x172442d7, 0xda8a0600, 0xa96f30bc, 0x163138aa, 0xe38dee4d, 0xb0fb0e4e])
add("SM4 S-box", "bytes", bytes.fromhex("d690e9fecce13db716b614c228fb2c05"))
add("DES initial permutation (IP)", "bytes", bytes([58, 50, 42, 34, 26, 18, 10, 2, 60, 52, 44, 36, 28, 20, 12, 4]))
add("DES S-box 1 (row 0)", "bytes", bytes([14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7]))
add("ChaCha20/Salsa20 sigma (32-byte key)", "bytes", b"expand 32-byte k")
add("ChaCha20/Salsa20 tau (16-byte key)", "bytes", b"expand 16-byte k")
add("Base64 alphabet", "bytes", b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")
add("Curve25519 prime 2^255-19", "int", bytes.fromhex("7f" + "ff" * 30 + "ed"))
add("secp256k1 field prime p", "int", bytes.fromhex("ff" * 24 + "fffffffefffffc2f"))
add("secp256k1 generator Gx", "int", bytes.fromhex("79be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798"))
add("NIST P-256 field prime p", "int", bytes.fromhex("ffffffff00000001000000000000000000000000ffffffffffffffffffffffff"))
add("TEA / XTEA delta 0x9e3779b9 (weak, common)", "w32", [0x9e3779b9], strong=False)


def patterns(kind, data):
    if kind == "w32":
        return [("LE", struct.pack("<%dI" % len(data), *data)), ("BE", struct.pack(">%dI" % len(data), *data))]
    if kind == "w64":
        return [("LE", struct.pack("<%dQ" % len(data), *data)), ("BE", struct.pack(">%dQ" % len(data), *data))]
    if kind == "int":
        return [("BE", data), ("LE", data[::-1])]
    return [("bytes", data)]


def main():
    p = Parser("cryptoconst", "Find known cryptographic constants in binaries (spot AES/SHA/MD5/ChaCha/CRC/curves).", [
        "cryptoconst libnative.so                 # summary of detected algorithms",
        "cryptoconst libnative.so -l              # list every offset (+ ELF section)",
        "cryptoconst firmware.bin -a 'sha|md5'    # only matching algorithm names",
        "cryptoconst app.bin --weak               # include weak/short constants (TEA delta)",
        "cryptoconst libnative.so --json",
        "cryptoconst -L                           # list all known constants",
    ])
    p.add_argument("file", nargs="?", help="binary to scan")
    p.add_argument("-L", "--list-constants", action="store_true", help="list built-in constants and exit")
    p.add_argument("-a", "--algo", metavar="REGEX", help="only algorithms whose name matches (case-insensitive)")
    p.add_argument("-l", "--list", action="store_true", help="list every hit offset")
    p.add_argument("--weak", action="store_true", help="include weak (short / very common) constants")
    p.add_argument("--max-hits", type=int, default=20, help="max offsets kept per constant (default 20)")
    p.add_argument("-o", "--offset", type=num, default=0, help="start offset")
    p.add_argument("-n", "--length", type=num, default=None, help="bytes to scan")
    p.add_argument("--max-mb", type=int, default=256, help="refuse inputs larger than this (default 256)")
    p.add_argument("--json", action="store_true", help="JSON output")
    a = p.parse_args()

    if a.list_constants:
        for name, kind, data, strong in C:
            print("%-42s %-6s %s" % (name, kind, "" if strong else "(weak)"))
        return
    if not a.file:
        p.error("the following arguments are required: file")
    try:
        sz = os.path.getsize(a.file)
        if (sz if a.length is None else a.length) > a.max_mb << 20:
            die("input larger than %d MB; use -o/-n or --max-mb" % a.max_mb)
        with open(a.file, "rb") as f:
            f.seek(a.offset)
            data = f.read(a.length if a.length is not None else -1)
    except OSError as e:
        die(str(e))
    try:
        elf = ELF(data) if (a.offset == 0 and data[:4] == b"\x7fELF") else None
    except ELFError:
        elf = None
    rx = re.compile(a.algo, re.I) if a.algo else None

    found = []
    for name, kind, pat_data, strong in C:
        if (not strong and not a.weak) or (rx and not rx.search(name)):
            continue
        for endian, pat in patterns(kind, pat_data):
            offs, i = [], data.find(pat)
            while i != -1 and len(offs) < a.max_hits:
                offs.append(i)
                i = data.find(pat, i + 1)
            if offs:
                hits = []
                for o in offs:
                    h = {"offset": a.offset + o}
                    if elf:
                        s = elf.section_at(o)
                        if s:
                            h["section"] = s["name"]
                    hits.append(h)
                found.append({"algorithm": name, "endian": endian, "pattern_bytes": len(pat), "hits": hits})

    if a.json:
        print(json.dumps(found, indent=2))
        return
    if not found:
        print("no known crypto constants found")
        return
    for f in found:
        secs = sorted(set(h.get("section", "") for h in f["hits"]) - {""})
        print("%-42s %-5s x%-3d first @ 0x%x%s" % (f["algorithm"], f["endian"], len(f["hits"]),
                                                  f["hits"][0]["offset"], ("  in " + ",".join(secs)) if secs else ""))
        if a.list:
            for h in f["hits"]:
                print("      0x%08x  %s" % (h["offset"], h.get("section", "")))
    print("\n%d constant set(s) matched. Presence of a constant suggests (not proves) that algorithm is used." % len(found),
          file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
