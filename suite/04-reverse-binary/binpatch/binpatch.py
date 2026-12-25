#!/usr/bin/env python3
"""binpatch - safe, scriptable binary patcher (offset patches, fills, search & replace)."""
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die

NUM = r"(?:0[xX][0-9a-fA-F]+|\d+)"
PATCH_RE = re.compile(r"^(%s)(?::([0-9a-fA-F]+))?=([0-9a-fA-F]+)$" % NUM)
FILL_RE = re.compile(r"^(%s):(%s)=([0-9a-fA-F]{2})$" % (NUM, NUM))


def hexs(b, limit=16):
    s = " ".join("%02x" % x for x in b[:limit])
    return s + (" ..." if len(b) > limit else "")


def parse_hex(s, what):
    s = s.replace(" ", "")
    if len(s) % 2:
        die("%s: odd number of hex digits" % what)
    try:
        return bytes.fromhex(s)
    except ValueError:
        die("%s: invalid hex" % what)


def find_all(data, pat):
    out, i = [], data.find(pat)
    while i != -1:
        out.append(i)
        i = data.find(pat, i + 1)
    return out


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
        # Some Android storage layers (FUSE / FAT) refuse rename; write in place.
        if os.path.exists(tmp):
            os.remove(tmp)
        with open(path, "r+b") as f:
            f.seek(0)
            f.write(data)
            f.truncate()


def main():
    p = Parser("binpatch", "Patch binaries safely: byte patches, fills, search & replace, backup/undo.", [
        "binpatch app.so -p 0x1a40=9090 --dry-run",
        "binpatch app.so -p 0x1a40:0f84=0f85         # verify old bytes first",
        "binpatch app.so -f 0x2000:16=00             # fill 16 bytes with 00",
        "binpatch app.so -r 74 75 --nth 2            # replace 2nd occurrence of hex 74",
        "binpatch app.so -s 'debug=1' 'debug=0' --all",
        "binpatch app.so -p 0x10=ff -o patched.so    # write to a new file",
        "binpatch app.so --undo                      # restore from app.so.bak",
    ])
    p.add_argument("file", help="file to patch")
    p.add_argument("-p", "--patch", action="append", default=[], metavar="OFF[:OLD]=NEW",
                   help="write NEW hex at OFF; optional OLD hex must match first (repeatable)")
    p.add_argument("-f", "--fill", action="append", default=[], metavar="OFF:LEN=BB",
                   help="fill LEN bytes at OFF with byte BB (repeatable)")
    p.add_argument("-r", "--replace", action="append", nargs=2, default=[], metavar=("OLD", "NEW"),
                   help="replace hex pattern OLD with NEW (same length) (repeatable)")
    p.add_argument("-s", "--replace-text", action="append", nargs=2, default=[], metavar=("OLD", "NEW"),
                   help="replace ASCII text OLD with NEW (same length, or use --pad)")
    p.add_argument("--pad", action="store_true", help="pad shorter NEW text with NUL bytes")
    p.add_argument("--all", action="store_true", help="replace every occurrence (default: first only)")
    p.add_argument("--nth", type=int, default=0, help="replace only the Nth occurrence (1-based)")
    p.add_argument("-o", "--out", help="write result to this file instead of patching in place")
    p.add_argument("--no-backup", action="store_true", help="do not create FILE.bak when patching in place")
    p.add_argument("-n", "--dry-run", action="store_true", help="show what would change, write nothing")
    p.add_argument("--undo", action="store_true", help="restore FILE from FILE.bak and exit")
    p.add_argument("--max-mb", type=int, default=256, help="refuse files larger than this (default 256)")
    p.add_argument("--json", action="store_true", help="JSON summary of changes")
    a = p.parse_args()

    bak = a.file + ".bak"
    if a.undo:
        if not os.path.exists(bak):
            die("no backup found: %s" % bak)
        shutil.copyfile(bak, a.file)
        print("restored %s from %s" % (a.file, bak))
        return
    if not (a.patch or a.fill or a.replace or a.replace_text):
        p.error("nothing to do: give -p, -f, -r or -s")
    try:
        if os.path.getsize(a.file) > a.max_mb * 1024 * 1024:
            die("file larger than %d MB (raise --max-mb)" % a.max_mb)
        with open(a.file, "rb") as f:
            data = bytearray(f.read())
    except OSError as e:
        die(str(e))

    changes = []

    def apply(off, new, label):
        if off < 0 or off + len(new) > len(data):
            die("%s: range 0x%x+%d is outside the file (size %d)" % (label, off, len(new), len(data)))
        old = bytes(data[off:off + len(new)])
        data[off:off + len(new)] = new
        changes.append({"op": label, "offset": off, "old": old.hex(), "new": new.hex()})

    for spec in a.patch:
        m = PATCH_RE.match(spec.replace(" ", ""))
        if not m:
            die("bad --patch '%s' (use OFFSET=HEX or OFFSET:OLDHEX=NEWHEX)" % spec)
        off, exp, new = int(m.group(1), 0), m.group(2), parse_hex(m.group(3), "patch")
        if exp:
            exp_b = parse_hex(exp, "patch old")
            cur = bytes(data[off:off + len(exp_b)])
            if cur != exp_b:
                die("patch at 0x%x: expected %s but file has %s" % (off, hexs(exp_b), hexs(cur)))
        apply(off, new, "patch")
    for spec in a.fill:
        m = FILL_RE.match(spec.replace(" ", ""))
        if not m:
            die("bad --fill '%s' (use OFFSET:LEN=BB)" % spec)
        off, ln, bb = int(m.group(1), 0), int(m.group(2), 0), bytes.fromhex(m.group(3))
        apply(off, bb * ln, "fill")

    reps = [(parse_hex(o, "replace old"), parse_hex(n, "replace new"), "replace") for o, n in a.replace]
    for o, n in a.replace_text:
        ob, nb = o.encode(), n.encode()
        if len(nb) < len(ob) and a.pad:
            nb += b"\0" * (len(ob) - len(nb))
        reps.append((ob, nb, "replace-text"))
    for old, new, label in reps:
        if not old:
            die("empty search pattern")
        if len(old) != len(new):
            die("%s: OLD and NEW must be the same length (%d vs %d); use --pad for text" % (label, len(old), len(new)))
        hits = find_all(bytes(data), old)
        if not hits:
            die("%s: pattern %s not found (nothing was written)" % (label, hexs(old)))
        if a.nth:
            if a.nth > len(hits):
                die("%s: only %d occurrence(s), --nth %d requested" % (label, len(hits), a.nth))
            hits = [hits[a.nth - 1]]
        elif not a.all:
            hits = hits[:1]
        for h in hits:
            apply(h, new, label)

    if a.json:
        print(json.dumps({"file": a.file, "dry_run": a.dry_run, "changes": changes}, indent=2))
    else:
        for c in changes:
            print("%-12s 0x%08x  %s -> %s" % (c["op"], c["offset"], hexs(bytes.fromhex(c["old"])),
                                              hexs(bytes.fromhex(c["new"]))))
        print("%d change(s)" % len(changes))
    if a.dry_run:
        if not a.json:
            print("dry run: nothing written")
        return
    if a.out:
        with open(a.out, "wb") as f:
            f.write(bytes(data))
        if not a.json:
            print("written to %s" % a.out)
        return
    if not a.no_backup:
        if os.path.exists(bak):
            print("note: keeping existing backup %s (original preserved)" % bak, file=sys.stderr)
        else:
            shutil.copy2(a.file, bak)
            print("backup: %s" % bak, file=sys.stderr)
    write_file(a.file, bytes(data))
    if not a.json:
        print("patched %s" % a.file)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
