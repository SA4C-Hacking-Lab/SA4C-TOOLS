"""Shared helpers for tools that scan files for text patterns (urlgrep, ipgrep)."""
import os
import re
import sys
import zipfile

ASCII_RUN = re.compile(rb"[\x09\x20-\x7e]{4,}")
UTF16_RUN = re.compile(rb"(?:[\x20-\x7e]\x00){4,}")


def segments(data, enc="ascii"):
    """Yield (file_offset, bytes_per_char, text) for printable runs."""
    if enc in ("ascii", "both"):
        for m in ASCII_RUN.finditer(data):
            yield m.start(), 1, m.group().decode("ascii")
    if enc in ("utf16", "both"):
        for m in UTF16_RUN.finditer(data):
            yield m.start(), 2, m.group().decode("utf-16le")


def _warn(msg):
    sys.stderr.write(msg + "\n")


def _read_one(path, inside_zip, max_bytes):
    try:
        if inside_zip and zipfile.is_zipfile(path):
            with zipfile.ZipFile(path) as z:
                for zi in z.infolist():
                    if zi.is_dir() or zi.file_size > max_bytes:
                        continue
                    try:
                        yield "%s!%s" % (path, zi.filename), z.read(zi)
                    except Exception:
                        continue
            return
        if os.path.getsize(path) > max_bytes:
            _warn("skip (larger than limit): %s" % path)
            return
        with open(path, "rb") as f:
            yield path, f.read()
    except OSError as e:
        _warn("%s: %s" % (path, e.strerror or e))


def iter_sources(paths, recursive=False, inside_zip=False, max_bytes=256 << 20):
    """Yield (label, bytes) for files, directories (-r), '-' (stdin) and zip/APK members."""
    for p in paths:
        if p == "-":
            yield "<stdin>", sys.stdin.buffer.read()
        elif os.path.isdir(p):
            if not recursive:
                _warn("skip directory (use -r): %s" % p)
                continue
            for root, _, files in os.walk(p):
                for fn in sorted(files):
                    for item in _read_one(os.path.join(root, fn), inside_zip, max_bytes):
                        yield item
        else:
            for item in _read_one(p, inside_zip, max_bytes):
                yield item


def defang_host(s):
    return s.replace(".", "[.]")
