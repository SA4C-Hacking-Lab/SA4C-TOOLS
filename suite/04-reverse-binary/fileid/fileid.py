#!/usr/bin/env python3
"""fileid - identify file types by magic bytes (not by extension)."""
import json
import os
import zipfile

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, paint, use_color

# (offset, magic, description, typical extensions)
MAGICS = [
    (0, b"\x7fELF", "ELF executable/library", {"", "so", "o", "elf", "bin", "ko"}),
    (0, b"MZ", "PE/DOS executable (EXE/DLL)", {"exe", "dll", "sys", "scr"}),
    (0, b"\xfe\xed\xfa\xce", "Mach-O 32-bit", {"", "dylib"}),
    (0, b"\xfe\xed\xfa\xcf", "Mach-O 64-bit", {"", "dylib"}),
    (0, b"\xce\xfa\xed\xfe", "Mach-O 32-bit (LE)", {"", "dylib"}),
    (0, b"\xcf\xfa\xed\xfe", "Mach-O 64-bit (LE)", {"", "dylib"}),
    (0, b"\xca\xfe\xba\xbe", "Java class / Mach-O universal", {"class", ""}),
    (0, b"dex\n", "Android DEX", {"dex"}),
    (0, b"\x00asm", "WebAssembly module", {"wasm"}),
    (0, b"\x89PNG\r\n\x1a\n", "PNG image", {"png"}),
    (0, b"\xff\xd8\xff", "JPEG image", {"jpg", "jpeg"}),
    (0, b"GIF8", "GIF image", {"gif"}),
    (0, b"BM", "BMP image", {"bmp"}),
    (0, b"%PDF", "PDF document", {"pdf"}),
    (0, b"PK\x03\x04", "ZIP archive", {"zip", "jar", "apk", "docx", "xlsx", "pptx", "aar", "war"}),
    (0, b"\x1f\x8b", "GZIP compressed", {"gz", "tgz"}),
    (0, b"BZh", "BZIP2 compressed", {"bz2"}),
    (0, b"\xfd7zXZ\x00", "XZ compressed", {"xz"}),
    (0, b"7z\xbc\xaf\x27\x1c", "7-Zip archive", {"7z"}),
    (0, b"Rar!\x1a\x07", "RAR archive", {"rar"}),
    (0, b"SQLite format 3\x00", "SQLite database", {"db", "sqlite", "sqlite3"}),
    (0, b"RIFF", "RIFF container (WAV/AVI/WEBP)", {"wav", "avi", "webp"}),
    (0, b"OggS", "Ogg media", {"ogg", "oga", "ogv"}),
    (0, b"ID3", "MP3 audio (ID3)", {"mp3"}),
    (0, b"#!", "Script (shebang)", {"sh", "py", "pl", "rb", ""}),
    (257, b"ustar", "TAR archive", {"tar"}),
]


def zip_detail(path):
    try:
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
    except Exception:
        return None
    if "AndroidManifest.xml" in names:
        return "Android APK"
    if any(n.endswith(".class") for n in names):
        return "Java JAR"
    if any(n.startswith("word/") for n in names):
        return "Word DOCX"
    if any(n.startswith("xl/") for n in names):
        return "Excel XLSX"
    return None


def identify(path):
    try:
        with open(path, "rb") as f:
            head = f.read(512)
    except OSError as e:
        return {"path": path, "type": "unreadable: %s" % e, "ok": False}
    ext = os.path.splitext(path)[1].lstrip(".").lower()
    desc, exts = None, set()
    for off, magic, d, e in MAGICS:
        if head[off:off + len(magic)] == magic:
            desc, exts = d, e
            break
    if desc is None:
        text = head and all(b in (9, 10, 13) or 32 <= b < 127 or b >= 128 for b in head)
        desc = "Text / unknown" if text else "Unknown binary data"
        return {"path": path, "type": desc, "ext": ext, "mismatch": False, "ok": True}
    if desc == "ZIP archive":
        sub = zip_detail(path)
        if sub:
            desc = sub
    mismatch = bool(ext) and ext not in exts and "" not in exts
    return {"path": path, "type": desc, "ext": ext, "mismatch": mismatch, "ok": True}


def walk(paths, recursive):
    for p in paths:
        if os.path.isdir(p):
            if recursive:
                for root, _, files in os.walk(p):
                    for fn in sorted(files):
                        yield os.path.join(root, fn)
            else:
                print("%s: directory (use -r)" % p)
        else:
            yield p


def main():
    p = Parser("fileid", "Identify file types by magic bytes, flag extension mismatches.", [
        "fileid a.out lib.so",
        "fileid -r ./downloads --mismatch",
        "fileid -b photo.jpg",
        "fileid -r . --json",
    ])
    p.add_argument("paths", nargs="+", help="files or directories")
    p.add_argument("-r", "--recursive", action="store_true", help="recurse into directories")
    p.add_argument("-b", "--brief", action="store_true", help="print only the type, no filename")
    p.add_argument("-m", "--mismatch", action="store_true",
                   help="show only files whose extension does not match content")
    p.add_argument("--json", action="store_true", help="JSON output")
    a = p.parse_args()
    color = use_color(a)

    results = [identify(f) for f in walk(a.paths, a.recursive)]
    if a.mismatch:
        results = [r for r in results if r.get("mismatch")]
    if a.json:
        print(json.dumps(results, indent=2))
        return
    for r in results:
        t = r["type"]
        if r.get("mismatch"):
            t += paint("  [extension mismatch: .%s]" % r["ext"], "33", color)
        print(t if a.brief else "%s: %s" % (r["path"], t))


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
