#!/usr/bin/env python3
"""carve - find and extract embedded files (PNG/JPEG/ZIP/APK/ELF/DEX/...) by signature and structure."""
import hashlib
import json
import os
import re
import struct
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die, num


def u16b(d, o):
    return struct.unpack_from(">H", d, o)[0]


def v_png(d, s):
    if d[s + 12:s + 16] != b"IHDR":
        return None
    p = s + 8
    while p + 12 <= len(d):
        ln = struct.unpack_from(">I", d, p)[0]
        typ = d[p + 4:p + 8]
        if not typ.isalpha():
            return None
        p += 12 + ln
        if typ == b"IEND":
            return p if p <= len(d) else None
    return None


def v_jpeg(d, s):
    p, n, sos = s + 2, len(d), False
    if n < s + 4 or d[s + 3] < 0xc0:
        return None
    while p + 2 <= n:
        if d[p] != 0xFF:
            return None
        m = d[p + 1]
        if m == 0xFF:
            p += 1
            continue
        if m == 0xD9:
            return p + 2 if sos else None
        if m == 0x00:
            return None
        if m == 0x01 or 0xD0 <= m <= 0xD8:
            p += 2
            continue
        if p + 4 > n:
            return None
        ln = u16b(d, p + 2)
        if ln < 2:
            return None
        p += 2 + ln
        if m == 0xDA:
            sos = True
            while True:
                q = d.find(b"\xff", p)
                if q < 0 or q + 1 >= n:
                    return None
                nx = d[q + 1]
                if nx == 0 or 0xD0 <= nx <= 0xD7:
                    p = q + 2
                    continue
                p = q
                break
    return None


def skip_sub(d, p):
    while p < len(d):
        l = d[p]
        p += 1 + l
        if l == 0:
            return p
    return None


def v_gif(d, s):
    if d[s:s + 6] not in (b"GIF87a", b"GIF89a") or s + 13 > len(d):
        return None
    pk = d[s + 10]
    p = s + 13
    if pk & 0x80:
        p += 3 * (1 << ((pk & 7) + 1))
    while p < len(d):
        b = d[p]
        if b == 0x3B:
            return p + 1
        if b == 0x21:
            p = skip_sub(d, p + 2)
        elif b == 0x2C:
            if p + 10 > len(d):
                return None
            lp = d[p + 9]
            p += 10
            if lp & 0x80:
                p += 3 * (1 << ((lp & 7) + 1))
            p = skip_sub(d, p + 1)
        else:
            return None
        if p is None:
            return None
    return None


def v_zip(d, s):
    e, tries = d.find(b"PK\x05\x06", s), 0
    while e != -1 and tries < 16:
        if e + 22 <= len(d):
            cd_size, cd_off = struct.unpack_from("<II", d, e + 12)
            clen = struct.unpack_from("<H", d, e + 20)[0]
            if s + cd_off + cd_size == e and e + 22 + clen <= len(d):
                return e + 22 + clen
        e = d.find(b"PK\x05\x06", e + 1)
        tries += 1
    return None


def v_gzip(d, s, max_expand=1 << 30):
    if len(d) < s + 18 or d[s + 3] & 0xe0:
        return None
    do, p, total = zlib.decompressobj(31), s, 0
    try:
        while p < len(d):
            blk = d[p:p + 65536]
            p += len(blk)
            total += len(do.decompress(blk, 1 << 20))
            while do.unconsumed_tail and not do.eof:
                total += len(do.decompress(do.unconsumed_tail, 1 << 20))
                if total > max_expand:
                    return None
            if do.eof:
                return p - len(do.unused_data)
            if total > max_expand:
                return None
    except zlib.error:
        return None
    return None


def v_elf(d, s):
    if len(d) < s + 64 or d[s + 4] not in (1, 2) or d[s + 5] not in (1, 2):
        return None
    is64, en = d[s + 4] == 2, "<" if d[s + 5] == 1 else ">"
    try:
        if is64:
            phoff, shoff = struct.unpack_from(en + "QQ", d, s + 32)
            ehs, phes, phn, shes, shn = struct.unpack_from(en + "HHHHH", d, s + 52)
        else:
            phoff, shoff = struct.unpack_from(en + "II", d, s + 28)
            ehs, phes, phn, shes, shn = struct.unpack_from(en + "HHHHH", d, s + 40)
        if (phn and phes not in (32, 56)) or (shn and shes not in (40, 64)):
            return None
        end = ehs
        if phn:
            end = max(end, phoff + phn * phes)
            for i in range(phn):
                o = s + phoff + i * phes
                po, pf = struct.unpack_from(en + ("Q", "I")[not is64], d, o + (8 if is64 else 4))[0], \
                    struct.unpack_from(en + ("Q", "I")[not is64], d, o + (32 if is64 else 16))[0]
                end = max(end, po + pf)
        if shn:
            end = max(end, shoff + shn * shes)
            for i in range(shn):
                o = s + shoff + i * shes
                typ = struct.unpack_from(en + "I", d, o + 4)[0]
                if typ == 8:
                    continue
                so, ssz = struct.unpack_from(en + ("QQ" if is64 else "II"), d, o + (24 if is64 else 16))
                end = max(end, so + ssz)
    except struct.error:
        return None
    return s + end if end > 64 and s + end <= len(d) else None


def v_dex(d, s):
    if not (d[s + 4:s + 7].isdigit() and d[s + 7:s + 8] == b"\0") or len(d) < s + 112:
        return None
    fsz, hsz, endian = struct.unpack_from("<III", d, s + 32)
    if hsz != 0x70 or endian != 0x12345678 or fsz < 0x70 or s + fsz > len(d):
        return None
    return s + fsz


def v_pdf(d, s):
    if not re.match(rb"%PDF-\d\.\d", d[s:s + 9]):
        return None
    nxt = d.find(b"%PDF-", s + 5)
    e = d.rfind(b"%%EOF", s, nxt if nxt != -1 else len(d))
    if e == -1:
        return None
    p = e + 5
    while p < len(d) and d[p] in (10, 13) and p < e + 7:
        p += 1
    return p


def v_sqlite(d, s):
    if len(d) < s + 100:
        return None
    ps = u16b(d, s + 16)
    ps = 65536 if ps == 1 else ps
    pages = struct.unpack_from(">I", d, s + 28)[0]
    if ps < 512 or ps & (ps - 1) or pages == 0 or s + ps * pages > len(d):
        return None
    return s + ps * pages


def v_bmp(d, s):
    if len(d) < s + 26 or d[s + 6:s + 10] != b"\0\0\0\0":
        return None
    size, = struct.unpack_from("<I", d, s + 2)
    off, dib = struct.unpack_from("<II", d, s + 10)
    if dib not in (12, 40, 52, 56, 64, 108, 124) or size < 26 or off >= size or s + size > len(d):
        return None
    return s + size


def v_riff(d, s):
    if d[s + 8:s + 12] not in (b"WAVE", b"AVI ", b"WEBP") or len(d) < s + 12:
        return None
    size, = struct.unpack_from("<I", d, s + 4)
    end = s + 8 + size + (size & 1)
    return end if end <= len(d) else None


def v_7z(d, s):
    if len(d) < s + 32:
        return None
    off, size = struct.unpack_from("<QQ", d, s + 12)
    end = s + 32 + off + size
    return end if end <= len(d) else None


def v_mp4(d, s):
    p, n, first = s, len(d), True
    while p + 8 <= n:
        size, typ = struct.unpack_from(">I4s", d, p)
        hdr = 8
        if size == 1:
            if p + 16 > n:
                break
            size, hdr = struct.unpack_from(">Q", d, p + 8)[0], 16
        elif size == 0:
            size = n - p
        if size < hdr or p + size > n or not re.fullmatch(rb"[A-Za-z0-9 ]{4}", typ):
            break
        if first and typ != b"ftyp":
            return None
        first = False
        p += size
    return p if (not first and p > s + 8) else None


# name -> (magic, start delta, validator, extension)
TYPES = {
    "png": (b"\x89PNG\r\n\x1a\n", 0, v_png, "png"),
    "jpeg": (b"\xff\xd8\xff", 0, v_jpeg, "jpg"),
    "gif": (b"GIF8", 0, v_gif, "gif"),
    "zip": (b"PK\x03\x04", 0, v_zip, "zip"),
    "gzip": (b"\x1f\x8b\x08", 0, v_gzip, "gz"),
    "elf": (b"\x7fELF", 0, v_elf, "elf"),
    "dex": (b"dex\n", 0, v_dex, "dex"),
    "pdf": (b"%PDF-", 0, v_pdf, "pdf"),
    "sqlite": (b"SQLite format 3\x00", 0, v_sqlite, "db"),
    "bmp": (b"BM", 0, v_bmp, "bmp"),
    "riff": (b"RIFF", 0, v_riff, "riff"),
    "7z": (b"7z\xbc\xaf\x27\x1c", 0, v_7z, "7z"),
    "mp4": (b"ftyp", -4, v_mp4, "mp4"),
}


def main():
    p = Parser("carve", "Find and extract embedded files by signature + structure (binwalk-lite).", [
        "carve firmware.bin                       # list embedded files",
        "carve firmware.bin -x out/               # extract them",
        "carve blob.bin -t png,jpeg,zip -m 1024   # only some types, >= 1 KiB",
        "carve disk.img --nested --hash           # also find files inside found files",
        "carve app.apk -t dex,elf --skip-whole    # DEX/ELF stored uncompressed in an APK",
        "carve mem.dump -o 0x100000 -n 0x200000 --json",
    ])
    p.add_argument("file", nargs="?", help="input file")
    p.add_argument("-t", "--types", default="all", help="comma list of types or 'all' (see -L)")
    p.add_argument("-L", "--list-types", action="store_true", help="list supported types and exit")
    p.add_argument("-x", "--extract", metavar="DIR", help="save carved files into DIR")
    p.add_argument("-m", "--min", type=num, default=16, help="ignore results smaller than N bytes (default 16)")
    p.add_argument("-o", "--offset", type=num, default=0, help="start scanning at this offset")
    p.add_argument("-n", "--length", type=num, default=None, help="bytes to scan")
    p.add_argument("--nested", action="store_true", help="also report files located inside already-found files")
    p.add_argument("--skip-whole", action="store_true", help="skip a result that is the entire input")
    p.add_argument("--hash", action="store_true", help="show SHA-256 of each carved file")
    p.add_argument("--max-mb", type=int, default=256, help="refuse to load more than this (default 256 MB)")
    p.add_argument("--json", action="store_true", help="JSON output")
    a = p.parse_args()

    if a.list_types:
        print("\n".join(TYPES))
        return
    if not a.file:
        p.error("the following arguments are required: file")
    names = list(TYPES) if a.types == "all" else [x.strip().lower() for x in a.types.split(",") if x.strip()]
    for n in names:
        if n not in TYPES:
            die("unknown type '%s' (see -L)" % n)
    try:
        size = os.path.getsize(a.file)
        want = (size - a.offset) if a.length is None else a.length
        if want > a.max_mb * 1024 * 1024:
            die("input larger than %d MB; use -o/-n windows or --max-mb" % a.max_mb)
        with open(a.file, "rb") as f:
            f.seek(a.offset)
            data = f.read(want)
    except OSError as e:
        die(str(e))

    hits = []
    for n in names:
        magic, delta, _v, _e = TYPES[n]
        for m in re.finditer(re.escape(magic), data):
            st = m.start() + delta
            if st >= 0:
                hits.append((st, n))
    hits.sort()

    results, covered = [], -1
    for st, n in hits:
        if st < covered and not a.nested:
            continue
        end = TYPES[n][2](data, st)
        if end is None or end - st < a.min:
            continue
        if a.skip_whole and st == 0 and end == len(data):
            continue
        blob = data[st:end]
        ext = TYPES[n][3]
        label = n
        if n == "zip" and b"AndroidManifest.xml" in blob:
            label, ext = "apk", "apk"
        elif n == "riff":
            label = ext = blob[8:12].decode("ascii", "replace").strip().lower()
        r = {"offset": a.offset + st, "size": end - st, "type": label}
        if a.hash:
            r["sha256"] = hashlib.sha256(blob).hexdigest()
        if a.extract:
            os.makedirs(a.extract, exist_ok=True)
            path = os.path.join(a.extract, "%08x_%s.%s" % (a.offset + st, label, ext))
            with open(path, "wb") as f:
                f.write(blob)
            r["saved"] = path
        results.append(r)
        covered = max(covered, end)

    if a.json:
        print(json.dumps(results, indent=2))
        return
    for r in results:
        line = "0x%08x  %9d bytes  %-8s" % (r["offset"], r["size"], r["type"])
        if "sha256" in r:
            line += "  " + r["sha256"]
        if "saved" in r:
            line += "  -> " + r["saved"]
        print(line)
    print("%d file(s) found" % len(results), file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
