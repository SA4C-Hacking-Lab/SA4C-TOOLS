#!/usr/bin/env python3
"""hexedit - scriptable (non-interactive) binary editor: write, insert, delete, fill, set ints, xor, copy, resize."""
import hashlib
import json
import os
import re
import shlex
import shutil
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import ui
from common import Parser, die

INTS = {"u8": "B", "i8": "b", "u16le": "<H", "u16be": ">H", "i16le": "<h", "i16be": ">h",
        "u32le": "<I", "u32be": ">I", "i32le": "<i", "i32be": ">i",
        "u64le": "<Q", "u64be": ">Q", "i64le": "<q", "i64be": ">q",
        "f32le": "<f", "f32be": ">f", "f64le": "<d", "f64be": ">d"}
HELP_OPS = """Edit commands (use with -e "..." repeatedly, or one per line in a -f script):
  w    OFF HEX..            overwrite bytes at OFF                 w 0x10 de ad be ef
  i    OFF HEX..            insert bytes (file grows)              i end 00 00
  d    OFF LEN              delete LEN bytes (file shrinks)        d 0x20 16
  fill OFF LEN BYTE         fill a range with one byte             fill 0x100 64 00
  set  OFF TYPE VALUE       write a number (u8 i8 u16le u16be u32le u32be u64le u64be,
                            i16*/i32*/i64*, f32le/be, f64le/be)    set 0x08 u32le 0x1000
  str  OFF TEXT [z]         write ASCII text (z = add NUL)         str 0x40 "v1.2" z
  xor  OFF LEN KEYHEX       xor a range with a repeating key       xor 0x200 256 5a
  copy SRC LEN DST          copy a range over another place        copy 0 16 0x1000
  swap OFF LEN UNIT         byte-swap each UNIT (2/4/8) bytes      swap 0x20 16 4
  rev  OFF LEN              reverse a range
  trunc SIZE                cut the file to SIZE bytes
  pad  SIZE [BYTE]          grow the file to SIZE (default 00)
  app  HEX..                append bytes
  rep  OLD NEW [all|N]      replace hex pattern (lengths may differ)
  ex   OFF LEN FILE         save a range to FILE (does not change the target)
Offsets: number (dec/0x), 'end', or 'end-8' / 'end+4'."""


def parse_off(tok, size):
    t = tok.strip().lower().replace(" ", "")
    if t.startswith("end"):
        rest = t[3:]
        if not rest:
            return size
        if rest[0] not in "+-" or len(rest) < 2:
            raise ValueError("bad offset '%s'" % tok)
        v = int(rest[1:], 0)
        return size - v if rest[0] == "-" else size + v
    return int(t, 0)


def hexb(args):
    s = "".join(args).replace("0x", "").replace(",", "")
    if len(s) % 2:
        raise ValueError("odd number of hex digits in '%s'" % " ".join(args))
    try:
        return bytes.fromhex(s)
    except ValueError:
        raise ValueError("'%s' is not valid hex" % " ".join(args))


def need(cond, msg):
    if not cond:
        raise ValueError(msg)


def run_op(buf, line, outdir_write):
    """Apply one command to buf (bytearray). Returns (op, offset, before, after, note)."""
    try:
        parts = shlex.split(line, comments=False)
    except ValueError as e:
        raise ValueError("cannot parse: %s" % e)
    need(parts, "empty command")
    op, a = parts[0].lower(), parts[1:]
    size = len(buf)

    def rng(off_tok, len_tok):
        off, ln = parse_off(off_tok, size), int(len_tok, 0)
        need(off >= 0 and ln >= 0 and off + ln <= size,
             "range 0x%x+%d is outside the file (size %d)" % (off, ln, size))
        return off, ln

    if op == "w":
        need(len(a) >= 2, "w OFF HEX..")
        off, data = parse_off(a[0], size), hexb(a[1:])
        need(0 <= off and off + len(data) <= size, "write at 0x%x+%d is outside the file (use i/app to grow)" % (off, len(data)))
        before = bytes(buf[off:off + len(data)]); buf[off:off + len(data)] = data
        return op, off, before, data, ""
    if op == "i":
        need(len(a) >= 2, "i OFF HEX..")
        off, data = parse_off(a[0], size), hexb(a[1:])
        need(0 <= off <= size, "insert offset outside the file")
        buf[off:off] = data
        return op, off, b"", data, ""
    if op == "d":
        need(len(a) == 2, "d OFF LEN")
        off, ln = rng(*a)
        before = bytes(buf[off:off + ln]); del buf[off:off + ln]
        return op, off, before, b"", ""
    if op == "fill":
        need(len(a) == 3, "fill OFF LEN BYTE")
        off, ln = rng(a[0], a[1]); b = hexb([a[2]])
        need(len(b) == 1, "BYTE must be one byte, e.g. 00 or ff")
        before = bytes(buf[off:off + ln]); buf[off:off + ln] = b * ln
        return op, off, before, b * ln, ""
    if op == "set":
        need(len(a) == 3, "set OFF TYPE VALUE")
        fmt = INTS.get(a[1].lower()); need(fmt, "unknown type '%s'" % a[1])
        val = float(a[2]) if fmt[-1] in "fd" else int(a[2], 0)
        try:
            data = struct.pack(fmt, val)
        except struct.error as e:
            raise ValueError("value %s does not fit %s (%s)" % (a[2], a[1], e))
        off = parse_off(a[0], size)
        need(0 <= off and off + len(data) <= size, "set at 0x%x is outside the file" % off)
        before = bytes(buf[off:off + len(data)]); buf[off:off + len(data)] = data
        return op, off, before, data, "%s = %s" % (a[1], a[2])
    if op == "str":
        need(len(a) in (2, 3), 'str OFF "TEXT" [z]')
        try:
            data = a[1].encode("latin-1").decode("unicode_escape").encode("latin-1")
        except (UnicodeError, ValueError):
            raise ValueError("TEXT must be ASCII (escapes like \\x00 \\n allowed)")
        if len(a) == 3 and a[2].lower() == "z":
            data += b"\0"
        off = parse_off(a[0], size)
        need(0 <= off and off + len(data) <= size, "string at 0x%x is outside the file" % off)
        before = bytes(buf[off:off + len(data)]); buf[off:off + len(data)] = data
        return op, off, before, data, ""
    if op == "xor":
        need(len(a) == 3, "xor OFF LEN KEYHEX")
        off, ln = rng(a[0], a[1]); key = hexb([a[2]]); need(key, "empty key")
        before = bytes(buf[off:off + ln])
        after = bytes(b ^ key[i % len(key)] for i, b in enumerate(before)); buf[off:off + ln] = after
        return op, off, before, after, "key %s" % key.hex()
    if op == "copy":
        need(len(a) == 3, "copy SRC LEN DST")
        src, ln = rng(a[0], a[1]); dst = parse_off(a[2], size)
        need(0 <= dst and dst + ln <= size, "destination range is outside the file")
        data = bytes(buf[src:src + ln]); before = bytes(buf[dst:dst + ln]); buf[dst:dst + ln] = data
        return op, dst, before, data, "from 0x%x" % src
    if op == "swap":
        need(len(a) == 3, "swap OFF LEN UNIT")
        off, ln = rng(a[0], a[1]); unit = int(a[2], 0)
        need(unit in (2, 4, 8) and ln % unit == 0, "UNIT must be 2, 4 or 8 and divide LEN")
        before = bytes(buf[off:off + ln])
        after = b"".join(before[i:i + unit][::-1] for i in range(0, ln, unit)); buf[off:off + ln] = after
        return op, off, before, after, "unit %d" % unit
    if op == "rev":
        need(len(a) == 2, "rev OFF LEN")
        off, ln = rng(*a); before = bytes(buf[off:off + ln]); buf[off:off + ln] = before[::-1]
        return op, off, before, before[::-1], ""
    if op == "trunc":
        need(len(a) == 1, "trunc SIZE")
        n = parse_off(a[0], size); need(0 <= n <= size, "trunc SIZE must be <= current size (use pad to grow)")
        before = bytes(buf[n:]); del buf[n:]
        return op, n, before, b"", ""
    if op == "pad":
        need(len(a) in (1, 2), "pad SIZE [BYTE]")
        n = parse_off(a[0], size); b = hexb([a[1]]) if len(a) == 2 else b"\0"
        need(n >= size and len(b) == 1, "pad SIZE must be >= current size; BYTE is one byte")
        add = b * (n - size); buf.extend(add)
        return op, size, b"", add, ""
    if op == "app":
        need(len(a) >= 1, "app HEX..")
        data = hexb(a); off = size; buf.extend(data)
        return op, off, b"", data, ""
    if op == "rep":
        need(len(a) in (2, 3), "rep OLD NEW [all|N]")
        old, new = hexb([a[0]]), hexb([a[1]]); need(old, "empty OLD pattern")
        hits, i = [], buf.find(old)
        while i != -1:
            hits.append(i); i = buf.find(old, i + len(old))
        need(hits, "pattern %s not found" % old.hex())
        mode = a[2].lower() if len(a) == 3 else "1"
        if mode == "all":
            sel = hits
        else:
            n = int(mode, 0); need(1 <= n <= len(hits), "only %d match(es), asked for #%d" % (len(hits), n)); sel = [hits[n - 1]]
        for h in reversed(sel):
            buf[h:h + len(old)] = new
        return op, sel[0], old, new, "%d match(es)" % len(sel)
    if op == "ex":
        need(len(a) == 3, "ex OFF LEN FILE")
        off, ln = rng(a[0], a[1]); data = bytes(buf[off:off + ln])
        outdir_write(a[2], data)
        return op, off, b"", data, "saved to %s" % a[2]
    raise ValueError("unknown command '%s' (see --commands)" % op)


def snippet(b, n, color_fn=None):
    if not b:
        return "-"
    s = " ".join("%02x" % x for x in b[:n]) + (" ..+%d" % (len(b) - n) if len(b) > n else "")
    return color_fn(s) if color_fn else s


def write_file(path, data):
    tmp = path + ".ltmp"
    try:
        with open(tmp, "wb") as f:
            f.write(data)
        try:
            shutil.copymode(path, tmp)
        except OSError:
            pass
        os.replace(tmp, path)
    except OSError:
        if os.path.exists(tmp):
            os.remove(tmp)
        with open(path, "r+b") as f:
            f.write(data)
            f.truncate(len(data))


def main():
    p = Parser("hexedit", "Scriptable binary editor: apply a list of edit commands, preview, back up, undo.", [
        "hexedit app.bin -e 'w 0x10 de ad be ef' -e 'set 0x20 u32le 4096' --dry-run",
        "hexedit app.bin -e 'i end 00 00' -e 'pad 0x1000'",
        "hexedit app.bin -e 'rep 7f454c46 7f454c47 all' -o patched.bin",
        "hexedit app.bin -f edits.txt            # one command per line, # comments",
        "hexedit app.bin -e 'ex 0x100 64 chunk.bin' --dry-run",
        "hexedit app.bin --undo                  # restore app.bin.bak",
        "hexedit --commands                      # full command reference",
    ])
    p.add_argument("file", nargs="?", help="file to edit")
    p.add_argument("-e", "--edit", action="append", default=[], metavar="CMD", help="edit command (repeatable)")
    p.add_argument("-f", "--script", metavar="FILE", help="read commands from FILE (run before -e commands)")
    p.add_argument("-o", "--out", help="write the result here instead of editing in place")
    p.add_argument("-n", "--dry-run", action="store_true", help="show what would change, write nothing")
    p.add_argument("--no-backup", action="store_true", help="in-place edit without creating FILE.bak")
    p.add_argument("--undo", action="store_true", help="restore FILE from FILE.bak and exit")
    p.add_argument("--commands", action="store_true", help="show the command reference and exit")
    p.add_argument("-b", "--bytes", type=int, default=0, help="bytes shown per before/after cell (default: fits screen)")
    p.add_argument("--max-mb", type=int, default=256, help="refuse files larger than this (default 256)")
    p.add_argument("--json", action="store_true", help="JSON summary")
    ui.add_args(p)
    a = p.parse_args()
    if a.commands:
        print(HELP_OPS)
        return
    if not a.file:
        p.error("FILE is required")
    bak = a.file + ".bak"
    if a.undo:
        if not os.path.exists(bak):
            die("no backup found: %s" % bak)
        shutil.copyfile(bak, a.file)
        print("restored %s from %s" % (a.file, bak))
        return

    cmds = []
    if a.script:
        try:
            for ln in open(a.script, encoding="utf-8", errors="replace").read().splitlines():
                ln = re.sub(r"\s+#.*$|^\s*#.*$", "", ln).strip()
                if ln:
                    cmds.append(ln)
        except OSError as e:
            die(str(e))
    cmds += a.edit
    if not cmds:
        p.error("nothing to do: give -e COMMAND or -f SCRIPT (see --commands)")
    try:
        if os.path.getsize(a.file) > a.max_mb * 1024 * 1024:
            die("file larger than %d MB (raise --max-mb)" % a.max_mb)
        orig = open(a.file, "rb").read()
    except OSError as e:
        die(str(e))

    buf, rows, extracted = bytearray(orig), [], []

    def stage_extract(path, data):
        extracted.append((path, data))
    for n, line in enumerate(cmds, 1):
        try:
            op, off, before, after, note = run_op(buf, line, stage_extract)
        except (ValueError, IndexError) as e:
            die("command #%d '%s': %s  (nothing was written)" % (n, line, e))
        rows.append({"n": n, "cmd": line, "op": op, "offset": off, "before": before, "after": after,
                     "note": note, "delta": len(after) - len(before) if op != "ex" else 0})

    final = bytes(buf)
    h0, h1 = hashlib.sha256(orig).hexdigest(), hashlib.sha256(final).hexdigest()
    mode = "dry run (nothing written)" if a.dry_run else ("write to %s" % a.out if a.out else
                                                          "in place" + ("" if a.no_backup else " + backup"))
    if a.json:
        print(json.dumps({"file": a.file, "mode": mode, "size_before": len(orig), "size_after": len(final),
                          "sha256_before": h0, "sha256_after": h1,
                          "changes": [{"n": r["n"], "cmd": r["cmd"], "offset": r["offset"], "before": r["before"].hex(),
                                       "after": r["after"].hex(), "size_delta": r["delta"], "note": r["note"]} for r in rows]},
                         indent=2))
    else:
        u = ui.UI(a)
        cell = a.bytes or (4 if u.width < 60 else 6 if u.width < 80 else 8)
        u.heading("Edit plan" if a.dry_run else "Edits applied")
        table = []
        for r in rows:
            d = r["delta"]
            table.append([str(r["n"]), r["op"], "0x%x" % r["offset"], ("%+d" % d) if d else "0",
                          snippet(r["before"], cell, lambda s: u.c(s, "red")),
                          snippet(r["after"], cell, lambda s: u.c(s, "green"))])
        u.table(["#", "Op", "Offset", "Size", "Before", "After"], table, ["r", "l", "r", "r", "l", "l"])
        notes = ["  #%d %s" % (r["n"], r["note"]) for r in rows if r["note"]]
        if notes:
            print(u.c("\n".join(notes), "gray"))
        delta = len(final) - len(orig)
        lines = ["%s  %s" % (u.c("File   ", "gray"), a.file),
                 "%s  %s" % (u.c("Mode   ", "gray"), mode),
                 "%s  %s -> %s bytes (%s)" % (u.c("Size   ", "gray"), format(len(orig), ","), format(len(final), ","),
                                              format(delta, "+,")),
                 "%s  %s -> %s" % (u.c("SHA-256", "gray"), h0[:12], u.c(h1[:12], "green" if h1 != h0 else "yellow"))]
        if h1 == h0 and any(r["op"] != "ex" for r in rows):
            lines.append(u.c("note: result is identical to the original", "yellow"))
        print()
        u.box("hexedit", lines)

    for path, data in extracted:
        if a.dry_run:
            continue
        with open(path, "wb") as f:
            f.write(data)
    if a.dry_run:
        return
    if a.out:
        with open(a.out, "wb") as f:
            f.write(final)
        return
    if final == orig:
        return
    if not a.no_backup:
        if os.path.exists(bak):
            sys.stderr.write("note: keeping existing backup %s (original preserved)\n" % bak)
        else:
            shutil.copy2(a.file, bak)
            sys.stderr.write("backup: %s\n" % bak)
    write_file(a.file, final)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
