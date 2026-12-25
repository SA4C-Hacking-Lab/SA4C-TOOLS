#!/usr/bin/env python3
"""apkinfo - inspect Android APK files: manifest info, permissions, components, libs, signatures."""
import json
import os
import re
import struct
import sys
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import Parser, die

COMPONENT_TAGS = {"activity": "activities", "activity-alias": "activities", "service": "services",
                  "receiver": "receivers", "provider": "providers"}
DANGEROUS = {"READ_SMS", "SEND_SMS", "RECEIVE_SMS", "READ_CONTACTS", "WRITE_CONTACTS", "READ_CALL_LOG",
             "CALL_PHONE", "RECORD_AUDIO", "CAMERA", "ACCESS_FINE_LOCATION", "ACCESS_COARSE_LOCATION",
             "ACCESS_BACKGROUND_LOCATION", "READ_EXTERNAL_STORAGE", "WRITE_EXTERNAL_STORAGE",
             "MANAGE_EXTERNAL_STORAGE", "READ_PHONE_STATE", "SYSTEM_ALERT_WINDOW", "BIND_ACCESSIBILITY_SERVICE",
             "REQUEST_INSTALL_PACKAGES", "READ_CALENDAR", "BODY_SENSORS"}


ANDROID = {1: "1.0", 2: "1.1", 3: "1.5", 4: "1.6", 5: "2.0", 6: "2.0.1", 7: "2.1", 8: "2.2",
           9: "2.3", 10: "2.3.3", 11: "3.0", 12: "3.1", 13: "3.2", 14: "4.0", 15: "4.0.3",
           16: "4.1", 17: "4.2", 18: "4.3", 19: "4.4", 20: "4.4W", 21: "5.0", 22: "5.1",
           23: "6.0", 24: "7.0", 25: "7.1", 26: "8.0", 27: "8.1", 28: "9", 29: "10", 30: "11",
           31: "12", 32: "12L", 33: "13", 34: "14", 35: "15", 36: "16"}
SIG_IDS = {0x7109871a: "v2", 0xf05368c0: "v3", 0x1b93ad61: "v3.1",
           0x2146444e: "play-metadata", 0x6dff800d: "source-stamp"}


def api(v):
    try:
        n = int(v)
    except (TypeError, ValueError):
        return str(v)
    return "API %d (Android %s)" % (n, ANDROID.get(n, "newer than this tool knows"))


def sig_block_ids(path):
    """Detect v2/v3/v3.1 signatures by walking the APK Signing Block."""
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            size = f.tell()
            tail = min(size, 65557)
            f.seek(size - tail)
            buf = f.read(tail)
            e = buf.rfind(b"PK\x05\x06")
            if e < 0:
                return []
            cd = struct.unpack_from("<I", buf, e + 16)[0]
            if cd < 32 or cd > size:
                return []
            f.seek(cd - 24)
            foot = f.read(24)
            if foot[8:] != b"APK Sig Block 42":
                return []
            blk = struct.unpack_from("<Q", foot, 0)[0]
            if blk < 24 or blk > cd:
                return []
            f.seek(cd - blk)
            pairs = f.read(blk - 24)
    except (OSError, struct.error):
        return []
    out, p = [], 0
    while p + 12 <= len(pairs):
        ln, pid = struct.unpack_from("<QI", pairs, p)
        out.append(SIG_IDS.get(pid, "0x%x" % pid))
        if ln < 4:
            break
        p += 8 + ln
    return out


def lib_alignment(z, path):
    """Where each .so starts inside the APK (Android 15+ wants 16 KB alignment when stored)."""
    res = {}
    try:
        with open(path, "rb") as f:
            for zi in z.infolist():
                m = re.match(r"lib/([^/]+)/.+\.so$", zi.filename)
                if not m:
                    continue
                f.seek(zi.header_offset)
                h = f.read(30)
                if len(h) < 30:
                    continue
                fn, ex = struct.unpack_from("<HH", h, 26)
                off = zi.header_offset + 30 + fn + ex
                res.setdefault(m.group(1), []).append({
                    "lib": zi.filename.split("/")[-1], "stored": zi.compress_type == 0,
                    "offset": off, "aligned_16k": off % 16384 == 0})
    except OSError:
        pass
    return res


def read_pool(d, o):
    _t, hsz, _sz, scount, _stc, flags, sstart, _ystart = struct.unpack_from("<HHIIIIII", d, o)
    utf8 = bool(flags & 0x100)
    offs = struct.unpack_from("<%dI" % scount, d, o + hsz)
    base = o + sstart
    out = []
    for so in offs:
        p = base + so
        if utf8:
            l = d[p]
            p += 1 + (1 if l & 0x80 else 0)
            bl = d[p]
            p += 1
            if bl & 0x80:
                bl = ((bl & 0x7f) << 8) | d[p]
                p += 1
            out.append(d[p:p + bl].decode("utf-8", "replace"))
        else:
            l = struct.unpack_from("<H", d, p)[0]
            p += 2
            if l & 0x8000:
                l = ((l & 0x7fff) << 16) | struct.unpack_from("<H", d, p)[0]
                p += 2
            out.append(d[p:p + l * 2].decode("utf-16le", "replace"))
    return out


def parse_axml(d):
    """Return a list of (tag, {attr: value}) for every start element."""
    if len(d) < 8 or struct.unpack_from("<H", d, 0)[0] != 0x0003:
        raise ValueError("not binary XML")
    pos, pool, elems = 8, [], []
    while pos + 8 <= len(d):
        t, _h, size = struct.unpack_from("<HHI", d, pos)
        if size < 8:
            break
        if t == 0x0001:
            pool = read_pool(d, pos)
        elif t == 0x0102:
            o = pos + 16
            _ns, name = struct.unpack_from("<II", d, o)
            astart, asize, acount = struct.unpack_from("<HHH", d, o + 8)
            attrs = {}
            for i in range(acount):
                _n, an, raw, _s, _r, dt, dat = struct.unpack_from("<IIIHBBI", d, o + astart + i * asize)
                key = pool[an] if an < len(pool) else str(an)
                if raw != 0xFFFFFFFF and raw < len(pool):
                    val = pool[raw]
                elif dt == 0x03 and dat < len(pool):
                    val = pool[dat]
                elif dt == 0x12:
                    val = bool(dat)
                elif dt == 0x10:
                    val = struct.unpack("<i", struct.pack("<I", dat))[0]
                elif dt == 0x11:
                    val = "0x%x" % dat
                elif dt == 0x01:
                    val = "@0x%x" % dat
                else:
                    val = dat
                attrs[key] = val
            elems.append((pool[name] if name < len(pool) else "?", attrs))
        pos += size
    return elems


def summarize_manifest(elems):
    m = {"package": None, "versionName": None, "versionCode": None, "minSdk": None, "targetSdk": None,
         "debuggable": False, "allowBackup": None, "permissions": [], "activities": [], "services": [],
         "receivers": [], "providers": []}
    for tag, at in elems:
        if tag == "manifest":
            m["package"] = at.get("package")
            m["versionName"] = at.get("versionName")
            m["versionCode"] = at.get("versionCode")
        elif tag == "uses-sdk":
            m["minSdk"] = at.get("minSdkVersion")
            m["targetSdk"] = at.get("targetSdkVersion")
        elif tag in ("uses-permission", "uses-permission-sdk-23"):
            if at.get("name"):
                m["permissions"].append(at["name"])
        elif tag == "application":
            m["debuggable"] = bool(at.get("debuggable", False))
            m["allowBackup"] = at.get("allowBackup")
        elif tag in COMPONENT_TAGS and at.get("name"):
            m[COMPONENT_TAGS[tag]].append(at["name"])
    return m


def main():
    p = Parser("apkinfo", "Inspect APK files: manifest, permissions, components, native libs, signatures.", [
        "apkinfo app.apk",
        "apkinfo app.apk -p --risky        # only sensitive permissions",
        "apkinfo app.apk -c -n -s",
        "apkinfo app.apk -l -g 'classes.*'  # list files matching regex",
        "apkinfo app.apk -x classes.dex -o out/",
        "apkinfo app.apk -a --json",
    ])
    p.add_argument("file", help="APK file path")
    p.add_argument("-m", "--manifest", action="store_true", help="show package/version/SDK (default)")
    p.add_argument("-p", "--permissions", action="store_true", help="list requested permissions")
    p.add_argument("--risky", action="store_true", help="with -p: show only sensitive permissions")
    p.add_argument("-c", "--components", action="store_true", help="list activities/services/receivers/providers")
    p.add_argument("-n", "--native", action="store_true", help="list native libraries by ABI")
    p.add_argument("-s", "--signatures", action="store_true", help="show signing files in META-INF")
    p.add_argument("-l", "--list", action="store_true", help="list all files in the archive")
    p.add_argument("-g", "--grep", metavar="REGEX", help="filter --list by regex")
    p.add_argument("-x", "--extract", metavar="NAME", help="extract one entry")
    p.add_argument("-o", "--out", default=".", help="output directory for --extract (default .)")
    p.add_argument("-a", "--all", action="store_true", help="show everything (except --list)")
    p.add_argument("--json", action="store_true", help="JSON output")
    a = p.parse_args()

    try:
        z = zipfile.ZipFile(a.file)
    except (OSError, zipfile.BadZipFile) as e:
        die("cannot open as APK/ZIP: %s" % e)
    names = z.namelist()

    if a.extract:
        if a.extract not in names:
            die("entry not found: %s" % a.extract)
        os.makedirs(a.out, exist_ok=True)
        dest = os.path.join(a.out, os.path.basename(a.extract))
        with open(dest, "wb") as f:
            f.write(z.read(a.extract))
        print("extracted -> %s" % dest)
        return

    mf = None
    manifest_note = None
    if "AndroidManifest.xml" in names:
        try:
            mf = summarize_manifest(parse_axml(z.read("AndroidManifest.xml")))
        except Exception as e:
            manifest_note = "manifest could not be decoded: %s" % e
    else:
        manifest_note = "no AndroidManifest.xml (not an APK?)"

    dex = sorted(n for n in names if re.fullmatch(r"classes\d*\.dex", n))
    libs = {}
    for n in names:
        mm = re.match(r"lib/([^/]+)/(.+\.so)$", n)
        if mm:
            libs.setdefault(mm.group(1), []).append(mm.group(2))
    sigs = [n for n in names if re.match(r"META-INF/.+\.(RSA|DSA|EC|SF|MF)$", n, re.I)]
    v2 = sig_block_ids(a.file)
    schemes = (["v1"] if any(s.upper().endswith((".RSA", ".DSA", ".EC")) for s in sigs) else []) + \
        [x for x in v2 if x in ("v2", "v3", "v3.1")]
    if os.path.exists(a.file + ".idsig"):
        schemes.append("v4 (.idsig)")
    align = lib_alignment(z, a.file)
    info = {"signing_schemes": schemes, "native_alignment": align, "manifest": mf, "dex_files": dex, "native_libs": libs, "meta_inf_signing": sigs,
            "has_resources_arsc": "resources.arsc" in names, "file_count": len(names)}

    if a.json:
        print(json.dumps(info, indent=2))
        return
    if not any((a.manifest, a.permissions, a.components, a.native, a.signatures, a.list, a.all)):
        a.manifest = True
    if a.manifest or a.all:
        if mf:
            print("Package   : %s" % mf["package"])
            print("Version   : %s (code %s)" % (mf["versionName"], mf["versionCode"]))
            print("Min SDK   : %s" % api(mf["minSdk"]))
            print("Target SDK: %s" % api(mf["targetSdk"]))
            print("Debuggable: %s" % ("YES" if mf["debuggable"] else "no"))
            print("Backup    : %s" % mf["allowBackup"])
        else:
            print(manifest_note)
        print("DEX files : %s" % (", ".join(dex) or "none"))
        print("Files     : %d" % len(names))
    if a.permissions or a.all:
        print("\nPermissions:")
        for perm in (mf["permissions"] if mf else []):
            risky = perm.split(".")[-1] in DANGEROUS
            if a.risky and not risky:
                continue
            print("  %s%s" % (perm, "   [sensitive]" if risky else ""))
    if a.components or a.all:
        for k in ("activities", "services", "receivers", "providers"):
            print("\n%s (%d):" % (k.capitalize(), len(mf[k]) if mf else 0))
            for c in (mf[k] if mf else []):
                print("  " + c)
    if a.native or a.all:
        print("\nNative libraries:")
        for abi, ls in sorted(libs.items()):
            print("  %s: %s" % (abi, ", ".join(sorted(ls))))
        if not libs:
            print("  (none)")
        bad = [(abi, x["lib"]) for abi, xs in align.items() if abi in ("arm64-v8a", "x86_64")
               for x in xs if x["stored"] and not x["aligned_16k"]]
        if bad:
            print("  WARNING: stored libs not 16KB-aligned in zip (Android 15+ 16KB-page devices):")
            for abi, lib in bad:
                print("    %s/%s" % (abi, lib))
        elif libs:
            print("  16KB zip alignment: ok for 64-bit ABIs (compressed libs are extracted at install)")
    if a.signatures or a.all:
        print("\nSigning schemes: %s" % (", ".join(schemes) or "none detected"))
        print("Signing files (v1):")
        for s in sigs or ["(none found; may use v2+ signing block)"]:
            print("  " + s)
    if a.list:
        rx = re.compile(a.grep) if a.grep else None
        print()
        for zi in z.infolist():
            if rx and not rx.search(zi.filename):
                continue
            print("%10d  %s" % (zi.file_size, zi.filename))


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        pass
