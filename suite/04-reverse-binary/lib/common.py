"""Shared helpers for all ltools. Every tool's --help ends with the credit line."""
import argparse
import os
import sys

if sys.version_info < (3, 6):
    sys.stderr.write("ltools needs Python 3.6 or newer (Termux: pkg install python)\n")
    sys.exit(2)
# Android shells sometimes use a non-UTF-8 locale; never crash on odd bytes.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except Exception:
        pass

CREDIT = "Created by Liton Islam"
VERSION = "1.0.0"


class Parser(argparse.ArgumentParser):
    def __init__(self, name, desc, examples=None, **kw):
        ex = ""
        if examples:
            ex = "Examples:\n" + "\n".join("  " + e for e in examples) + "\n\n"
        footer = "-" * 48 + "\n" + CREDIT + "\n"
        super().__init__(
            prog=name,
            description=desc,
            epilog=ex + footer,
            formatter_class=argparse.RawDescriptionHelpFormatter,
            **kw,
        )
        self.add_argument("-V", "--version", action="version",
                          version="%s %s - %s" % (name, VERSION, CREDIT))
        self.add_argument("--no-color", action="store_true",
                          help="disable colored output")


def use_color(args=None):
    if args is not None and getattr(args, "no_color", False):
        return False
    if os.environ.get("NO_COLOR"):
        return False
    return sys.stdout.isatty()


def paint(text, code, enabled=True):
    return "\033[%sm%s\033[0m" % (code, text) if enabled else text


def num(x):
    """argparse type: accepts decimal or 0x hex."""
    return int(x, 0)


def read_input(path, offset=0, length=None, max_bytes=512 * 1024 * 1024):
    """Read bytes from a file (or '-' for stdin) with optional offset/length."""
    if path == "-":
        data = sys.stdin.buffer.read()
        data = data[offset:]
        return data if length is None else data[:length]
    size = os.path.getsize(path)
    want = (size - offset) if length is None else length
    if want > max_bytes:
        raise SystemExit("error: refusing to load %d bytes (limit %d); use -n" % (want, max_bytes))
    with open(path, "rb") as f:
        f.seek(offset)
        return f.read(want)


def die(msg, code=1):
    sys.stderr.write("error: %s\n" % msg)
    sys.exit(code)

