#!/usr/bin/env python3
"""packerdet - detect packed / protected binaries (ELF, PE, DEX) and Android APK protectors."""
import json
import math
import os
import re
import struct
import sys
import zipfile
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import ui
from common import Parser, die
from elfx import ELF, ELFError

# ---------------------------------------------------------------- knowledge base
# Artifacts publicly reported for Android protectors (names of native libs, files, stub classes).
ANDROID_PROTECTORS = [
    {"name": "360 Jiagu (Qihoo)", "libs": r"libjiagu(_a64|_x86|_x64|_art)?\.so|libprotectClass\.so",
     "classes": ["com.stub.StubApp"]},
    {"name": "Tencent Legu", "libs": r"libshell[ax]?-[\d.]+\.so|libtup\.so|libtosprotection[\w.-]*\.so",
     "classes": ["com.tencent.StubShell.TxAppEntry"]},
    {"name": "Bangcle / SecNeo", "libs": r"libsecexe\.so|libsecmain\.so|libSecShell\.so|libDexHelper(-x86)?\.so",
     "classes": ["com.secneo.apkwrapper"]},
    {"name": "Ijiami", "libs": r"libexecmain\.so|libexec\.so", "files": ["ijiami.dat", "ijiami.ajm"],
     "classes": ["s.h.e.l.l.S"]},
    {"name": "Baidu Protect", "libs": r"libbaiduprotect\.so", "files": ["baiduprotect1.jar"],
     "classes": ["com.baidu.protect.StubApplication"]},
    {"name": "Alibaba Aliprotect", "libs": r"libmobisec\.so"},
    {"name": "NetEase Yidun", "libs": r"libnesec\.so"},
    {"name": "NAGA / Chaosvmp", "libs": r"libchaosvmp\.so|libddog\.so|libfdog\.so"},
    {"name": "APKProtect", "libs": r"libapkprotect2\.so"},
    {"name": "Payegis (Egis)", "libs": r"libegis\.so"},
]
PE_SECTIONS = {
    "UPX0": "UPX", "UPX1": "UPX", "UPX2": "UPX", ".aspack": "ASPack", ".adata": "ASPack",
    ".nsp0": "NsPack", ".nsp1": "NsPack", ".nsp2": "NsPack", ".mpress1": "MPRESS", ".mpress2": "MPRESS",
    ".vmp0": "VMProtect", ".vmp1": "VMProtect", ".vmp2": "VMProtect", ".themida": "Themida/WinLicense",
    ".enigma1": "Enigma Protector", ".enigma2": "Enigma Protector", ".petite": "Petite", "pec1": "PECompact",
    "pec2": "PECompact", ".packed": "generic packer", ".yp": "Y0da Protector",
}
LOADER_APIS = {"loadlibrarya", "loadlibraryw", "getprocaddress", "virtualprotect", "virtualalloc",
               "virtualfree", "exitprocess", "getmodulehandlea", "getmodulehandlew"}
MEDIA_MAGIC = (b"\x89PNG", b"\xff\xd8\xff", b"GIF8", b"PK\x03\x04", b"\x1f\x8b", b"OggS", b"ID3", b"RIFF",
               b"\x00\x00\x00", b"wOF", b"BZh", b"\xfd7zXZ", b"7z\xbc\xaf")


def entropy(buf, limit=1 << 20):
    buf = buf[:limit]
    if not buf:
        return 0.0
    n = len(buf)
    return -sum(c / n * math.log2(c / n) for c in Counter(buf).values())


class Report:
    def __init__(self, path, kind, size):
        self.path, self.kind, self.size = path, kind, size
        self.findings, self.sections = [], []

    def add(self, level, title, detail="", weight=0):
        self.findings.append({"level": level, "title": title, "detail": detail, "weight": weight})

    @property
    def score(self):
        return min(100, sum(f["weight"] for f in self.findings))

    @property
    def verdict(self):
        s = self.score
        if s >= 50:
            return "likely packed / protected"
        if s >= 20:
            return "suspicious"
        return "weak signals only" if s >= 10 else "no packer indicators"


def has_string(buf, dotted):
    return any(v in buf for v in (dotted.encode(), dotted.encode("utf-16le"), dotted.replace(".", "/").encode()))


# ---------------------------------------------------------------- ELF
def analyze_elf(data, rep, prefix=""):
    try:
        e = ELF(data)
    except ELFError as ex:
        rep.add("low", prefix + "Unreadable ELF", str(ex), 10)
        return
    if b"UPX!" in data or b"This file is packed with the UPX" in data:
        rep.add("high", prefix + "UPX packer signature", "found 'UPX!' marker", 70)
    secs = [s for s in e.sections if s["index"] != 0]
    if not e.sections:
        rep.add("low", prefix + "No section headers", "stripped (hardened/protected libs often do this)", 8)
    elif e.shoff + e.shnum * e.shentsize > len(data):
        rep.add("medium", prefix + "Section header table is truncated",
                "points past end of file (anti-analysis trick?)", 15)
    for sg in e.segments:
        if sg["type"] == 1 and sg["flags"] & 1 and sg["flags"] & 2:
            rep.add("medium", prefix + "Writable + executable segment", "LOAD at 0x%x (self-modifying code?)" % sg["vaddr"], 15)
            break
    hot = []
    for s in secs:
        if s["type"] != 8 and s["size"] >= 4096 and s["offset"] + s["size"] <= len(data):
            en = entropy(data[s["offset"]:s["offset"] + s["size"]])
            rep.sections.append({"name": prefix + s["name"], "size": s["size"], "entropy": round(en, 3),
                                 "flags": "%s%s%s" % ("A" if s["flags"] & 2 else "-", "W" if s["flags"] & 1 else "-",
                                                      "X" if s["flags"] & 4 else "-")})
            if en >= 7.2:
                hot.append("%s (%.2f)" % (s["name"], en))
    if not secs:
        for sg in e.segments:
            if sg["type"] == 1 and sg["filesz"] >= 4096:
                en = entropy(data[sg["offset"]:sg["offset"] + sg["filesz"]])
                rep.sections.append({"name": prefix + "LOAD@0x%x" % sg["vaddr"], "size": sg["filesz"],
                                     "entropy": round(en, 3), "flags": "%s%s%s" % (
                                         "R" if sg["flags"] & 4 else "-", "W" if sg["flags"] & 2 else "-",
                                         "X" if sg["flags"] & 1 else "-")})
                if en >= 7.2:
                    hot.append("LOAD@0x%x (%.2f)" % (sg["vaddr"], en))
    if hot:
        rep.add("medium", prefix + "High-entropy code/data", ", ".join(hot[:3]), 15 if len(hot) == 1 else 25)
    if secs and e.entry and e.type == 2:
        txt = [s for s in secs if s["name"] in (".text", ".init")]
        if txt and not any(s["offset"] <= e.entry - (s["addr"] - s["offset"]) < s["offset"] + s["size"] for s in txt):
            rep.add("medium", prefix + "Entry point outside .text", "entry 0x%x" % e.entry, 15)
    ends = [sg["offset"] + sg["filesz"] for sg in e.segments] + [s["offset"] + s["size"] for s in secs if s["type"] != 8]
    if e.shoff and e.shnum:
        ends.append(e.shoff + e.shnum * e.shentsize)
    last = min(max(ends) if ends else 0, len(data))
    if len(data) - last > 4096:
        tail = data[last:]
        en = entropy(tail)
        rep.add("medium" if en >= 7.2 else "info", prefix + "Appended data (overlay)",
                "%d bytes after last segment, entropy %.2f" % (len(tail), en), 12 if en >= 7.2 else 0)
    try:
        und = [s for s in e.symbols() if s["shndx"] == 0 and s["name"] and s["scope"] == "dyn"]
        if e.type == 2 and len(und) <= 3:
            rep.add("low", prefix + "Almost no dynamic imports", "%d undefined symbols" % len(und), 10)
    except Exception:
        pass


# ---------------------------------------------------------------- PE
def analyze_pe(data, rep):
    u16 = lambda o: struct.unpack_from("<H", data, o)[0]
    u32 = lambda o: struct.unpack_from("<I", data, o)[0]
    pe = u32(0x3c)
    if data[pe:pe + 4] != b"PE\0\0":
        rep.add("low", "Bad PE signature", "", 10)
        return
    nsec, optsz = u16(pe + 6), u16(pe + 20)
    opt = pe + 24
    p64 = u16(opt) == 0x20b
    entry = u32(opt + 16)
    nrva = u32(opt + (108 if p64 else 92))
    dd = opt + (112 if p64 else 96)
    dirs = [(u32(dd + 8 * i), u32(dd + 8 * i + 4)) for i in range(min(nrva, 16))]
    secs = []
    for i in range(nsec):
        o = opt + optsz + 40 * i
        nm = data[o:o + 8].split(b"\0")[0].decode("latin-1")
        vs, va, rs, rp = struct.unpack_from("<IIII", data, o + 8)
        secs.append({"name": nm, "vsize": vs, "vaddr": va, "rawsize": rs, "rawptr": rp, "flags": u32(o + 36)})
    if b"UPX!" in data:
        rep.add("high", "UPX packer signature", "found 'UPX!' marker", 70)
    packers = sorted(set(PE_SECTIONS[s["name"].lower()] for s in secs if s["name"].lower() in PE_SECTIONS))
    if packers:
        rep.add("high", "Packer section names", ", ".join(packers), 50)
    odd = [s["name"] for s in secs if not re.fullmatch(r"[\x20-\x7e]*", s["name"]) or not s["name"]]
    if odd:
        rep.add("low", "Unusual section names", ", ".join(repr(x) for x in odd[:4]), 10)
    for s in secs:
        en = entropy(data[s["rawptr"]:s["rawptr"] + s["rawsize"]]) if s["rawsize"] >= 512 else 0.0
        rep.sections.append({"name": s["name"], "size": s["rawsize"], "entropy": round(en, 3), "flags": "%s%s%s" % (
            "R" if s["flags"] & 0x40000000 else "-", "W" if s["flags"] & 0x80000000 else "-",
            "X" if s["flags"] & 0x20000000 else "-")})
    hot = ["%s (%.2f)" % (s["name"], s["entropy"]) for s in rep.sections if s["entropy"] >= 7.0]
    if hot:
        rep.add("medium", "High-entropy sections", ", ".join(hot[:3]), 15)
    wx = [s["name"] for s in secs if s["flags"] & 0x20000000 and s["flags"] & 0x80000000]
    if wx:
        rep.add("medium", "Writable + executable section", ", ".join(wx[:3]), 10)
    ghost = [s["name"] for s in secs if s["rawsize"] == 0 and s["vsize"] > 0x1000 and s["flags"] & 0x20000000]
    if ghost:
        rep.add("medium", "Empty on disk, large in memory (unpack space)", ", ".join(ghost), 15)
    holder = [s for s in secs if s["vaddr"] <= entry < s["vaddr"] + max(s["vsize"], s["rawsize"])]
    if holder and secs:
        idx = secs.index(holder[0])
        if idx == len(secs) - 1 and len(secs) > 1:
            rep.add("medium", "Entry point in the last section", holder[0]["name"], 20)
        elif idx > 0 and holder[0]["name"].lower() not in (".text", "code", ".code"):
            rep.add("low", "Entry point not in the first/code section", holder[0]["name"], 8)
    # imports
    def r2o(rva):
        for s in secs:
            if s["vaddr"] <= rva < s["vaddr"] + max(s["vsize"], s["rawsize"]):
                return rva - s["vaddr"] + s["rawptr"]
        return None
    funcs = []
    if len(dirs) > 1 and dirs[1][0]:
        o, step, guard = r2o(dirs[1][0]), 8 if p64 else 4, 0
        while o is not None and o + 20 <= len(data) and guard < 500:
            oft, _t, _f, nm, ft = struct.unpack_from("<IIIII", data, o)
            if not (oft or nm or ft):
                break
            t, k = r2o(oft or ft), 0
            while t is not None and t + step <= len(data) and k < 5000:
                v = struct.unpack_from("<Q" if p64 else "<I", data, t)[0]
                if v == 0:
                    break
                if not v >> (63 if p64 else 31):
                    ho = r2o(v & 0x7fffffff)
                    if ho is not None:
                        end = data.find(b"\0", ho + 2)
                        funcs.append(data[ho + 2:end].decode("latin-1"))
                t += step
                k += 1
            o += 20
            guard += 1
    if len(funcs) <= 6:
        rep.add("medium", "Tiny import table", "%d imported function(s)" % len(funcs), 15)
    if funcs and all(f.lower() in LOADER_APIS for f in funcs):
        rep.add("high", "Imports are loader APIs only", ", ".join(sorted(set(funcs)))[:60], 15)
    over = max([s["rawptr"] + s["rawsize"] for s in secs] + [0])
    if len(data) - over > 1024:
        en = entropy(data[over:])
        rep.add("medium" if en >= 7.2 else "info", "Appended data (overlay)",
                "%d bytes, entropy %.2f" % (len(data) - over, en), 8 if en >= 7.2 else 0)


# ---------------------------------------------------------------- DEX / APK
def analyze_dex(data, rep, label="DEX"):
    if data[:4] != b"dex\n":
        rep.add("medium", label + ": missing DEX magic", "name says .dex but content differs (encrypted payload?)", 30)
        return
    classes = struct.unpack_from("<I", data, 96)[0] if len(data) >= 112 else 0
    en = entropy(data[112:])
    rep.sections.append({"name": label, "size": len(data), "entropy": round(en, 3), "flags": "%d classes" % classes})
    if en >= 7.2:
        rep.add("high", label + ": encrypted/compressed body", "entropy %.2f (normal DEX is ~5-6.5)" % en, 40)
    return classes


def analyze_zip(path, rep):
    try:
        z = zipfile.ZipFile(path)
    except zipfile.BadZipFile:
        rep.add("low", "Corrupt ZIP/APK", "", 10)
        return
    names = z.namelist()
    infos = {i.filename: i for i in z.infolist()}
    manifest = z.read("AndroidManifest.xml") if "AndroidManifest.xml" in names else b""
    dexes = sorted(n for n in names if re.fullmatch(r"classes\d*\.dex", n))
    dexdata = {}
    for n in dexes:
        if infos[n].file_size < 64 << 20:
            dexdata[n] = z.read(n)
    found = set()
    for p in ANDROID_PROTECTORS:
        ev = []
        rx = re.compile(p["libs"]) if p.get("libs") else None
        for n in names:
            base = n.rsplit("/", 1)[-1]
            if (rx and n.startswith("lib/") and rx.fullmatch(base)) or base in p.get("files", []):
                ev.append(n)
        for cls in p.get("classes", []):
            if has_string(manifest, cls) or any(has_string(b, cls) for b in dexdata.values()):
                ev.append("class " + cls)
        if ev:
            found.add(p["name"])
            rep.add("high", "Protector: " + p["name"], "; ".join(sorted(set(ev))[:3]), 70)
    total_classes = None
    if dexes:
        counts = []
        for n in dexes:
            if n in dexdata:
                c = analyze_dex(dexdata[n], rep, n)
                if c is not None:
                    counts.append((n, c))
        total_classes = sum(c for _, c in counts)
        if counts and total_classes <= 10 and any(n.startswith("lib/") for n in names):
            rep.add("medium", "Stub-like DEX", "only %d class(es) in %d dex file(s) plus native libs (also normal for NativeActivity apps)" % (total_classes, len(counts)), 15)
    # opaque / hidden payloads
    opaque, hidden = [], []
    for n in names:
        i = infos[n]
        if i.is_dir() or i.file_size < 4096:
            continue
        if n.startswith(("assets/", "res/raw/", "res/")) and i.file_size < 64 << 20:
            head = z.read(n)[:262144]
            if head[:4] == b"dex\n" or (head[:4] == b"PK\x03\x04" and not n.endswith((".apk", ".zip", ".jar", ".docx", ".xlsx"))):
                hidden.append(n)
            elif i.file_size >= 65536 and not head.startswith(MEDIA_MAGIC) and entropy(head) >= 7.6:
                opaque.append("%s (%.2f)" % (n, entropy(head)))
    if total_classes is not None and total_classes <= 10 and (opaque or hidden):
        rep.add("medium", "Stub DEX + hidden payload", "%d class(es) in DEX, but large opaque/embedded data in assets "
                "(typical of a loader stub)" % total_classes, 25)
    if hidden:
        rep.add("medium", "Hidden DEX/JAR/APK in assets", ", ".join(hidden[:3]), 15)
    if opaque:
        rep.add("low", "Opaque high-entropy assets", ", ".join(opaque[:3]), min(20, 10 * len(opaque)))
    # native libs
    libs = [n for n in names if re.match(r"lib/[^/]+/.+\.so$", n) and infos[n].file_size < 40 << 20]
    sus = 0
    for n in libs[:16]:
        sub = Report(n, "ELF", infos[n].file_size)
        try:
            analyze_elf(z.read(n), sub, prefix="")
        except Exception:
            continue
        if sub.score >= 50:
            rep.add("high", "Packed native library", "%s (score %d)" % (n, sub.score), 40)
            sus += 1
        elif sub.score >= 25:
            rep.add("medium", "Suspicious native library", "%s (score %d)" % (n, sub.score), 10)
            sus += 1
    rep.add("info", "Archive contents", "%d files, %d dex, %d native libs (%d analysed)" % (
        len(names), len(dexes), len(libs), min(len(libs), 16)))


# ---------------------------------------------------------------- driver
def analyze(path):
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError as e:
        return None, str(e)
    if data[:4] == b"\x7fELF":
        kind = "ELF"
    elif data[:2] == b"MZ":
        kind = "PE"
    elif data[:4] == b"dex\n":
        kind = "DEX"
    elif data[:2] == b"PK":
        kind = "APK/ZIP"
    else:
        kind = "raw data"
    rep = Report(path, kind, len(data))
    try:
        if kind == "ELF":
            analyze_elf(data, rep)
        elif kind == "PE":
            analyze_pe(data, rep)
        elif kind == "DEX":
            analyze_dex(data, rep)
        elif kind == "APK/ZIP":
            analyze_zip(path, rep)
        else:
            en = entropy(data)
            rep.add("medium" if en >= 7.5 else "info", "Overall entropy", "%.2f / 8.00" % en, 40 if en >= 7.5 else 0)
    except (struct.error, IndexError, ValueError) as e:
        rep.add("low", "Parsing stopped early", "malformed structure: %s (possible anti-analysis trick)" % e, 12)
    if not any(f["weight"] for f in rep.findings):
        rep.add("ok", "No packer indicators found", "heuristics only; absence is not proof")
    return rep, None


LEVEL = {"high": ("HIGH", "bad"), "medium": ("MEDIUM", "warn"), "low": ("LOW", "info"), "info": ("INFO", "mute"),
         "ok": ("OK", "ok")}


def main():
    p = Parser("packerdet", "Detect packed/protected binaries and Android APK protectors (heuristic indicators).", [
        "packerdet libfoo.so",
        "packerdet app.apk                       # known protectors, stub DEX, packed native libs",
        "packerdet a.exe -S                      # also show per-section entropy",
        "packerdet ./samples -r --min-score 20   # scan a folder, show only suspicious files",
        "packerdet app.apk --json",
    ])
    p.add_argument("paths", nargs="+", help="files or directories")
    p.add_argument("-r", "--recursive", action="store_true", help="recurse into directories")
    p.add_argument("-S", "--sections", action="store_true", help="show per-section entropy table")
    p.add_argument("-v", "--verbose", action="store_true", help="show the weight of each indicator")
    p.add_argument("--min-score", type=int, default=0, help="only report files with score >= N")
    p.add_argument("--json", action="store_true", help="JSON output")
    ui.add_args(p)
    a = p.parse_args()
    u = ui.UI(a)

    files = []
    for pa in a.paths:
        if os.path.isdir(pa):
            if not a.recursive:
                sys.stderr.write("skip directory (use -r): %s\n" % pa)
                continue
            for root, _, fs in os.walk(pa):
                files += [os.path.join(root, f) for f in sorted(fs)]
        else:
            files.append(pa)
    reports = []
    for f in files:
        rep, err = analyze(f)
        if err:
            sys.stderr.write("%s: %s\n" % (f, err))
        elif rep.score >= a.min_score:
            reports.append(rep)
    if not reports:
        print("nothing to report")
        return
    if a.json:
        print(json.dumps([{"file": r.path, "type": r.kind, "size": r.size, "score": r.score, "verdict": r.verdict,
                           "findings": r.findings, "sections": r.sections} for r in reports], indent=2))
        return

    for r in reports:
        level = "bad" if r.score >= 50 else ("warn" if r.score >= 20 else "ok")
        color = {"bad": "red", "warn": "yellow", "ok": "green"}[level]
        u.box("packerdet", [
            "%s  %s" % (u.c("File   ", "gray"), r.path),
            "%s  %s  %s" % (u.c("Type   ", "gray"), r.kind, u.c("(%s)" % u.human(r.size), "gray")),
            "%s  %s %3d/100  %s" % (u.c("Score  ", "gray"), u.bar(r.score / 100.0, 24, color), r.score,
                                    u.badge(r.verdict.upper(), level)),
        ])
        rows = []
        for f in sorted(r.findings, key=lambda x: -x["weight"]):
            lab, lvl = LEVEL.get(f["level"], ("INFO", "mute"))
            detail = f["detail"] + ("  [+%d]" % f["weight"] if a.verbose and f["weight"] else "")
            rows.append([u.badge(lab, lvl), f["title"], detail])
        u.table(["Level", "Indicator", "Detail"], rows)
        if a.sections and r.sections:
            srows = [[s["name"], u.human(s["size"]), "%.2f" % s["entropy"],
                      u.bar(s["entropy"] / 8.0, 16, u.meter_color(s["entropy"], 6.5, 7.2)), s["flags"]] for s in r.sections]
            print()
            u.table(["Section", "Size", "H", "Entropy 0-8", "Flags"], srows, ["l", "r", "r", "l", "l"])
        print()
    if len(reports) > 1:
        rows = [[r.path, r.kind, str(r.score), r.verdict] for r in sorted(reports, key=lambda x: -x.score)]
        u.table(["File", "Type", "Score", "Verdict"], rows, ["l", "l", "r", "l"], title="Summary")


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
