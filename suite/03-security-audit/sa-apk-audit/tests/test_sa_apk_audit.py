import hashlib, json, os, struct, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-apk-audit")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=60, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


def axml(elements):
    strings = []

    def ix(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)

    body = b""
    for tag, attrs in elements:
        a = b""
        for k, v in attrs.items():
            if isinstance(v, bool):
                raw, t, d = 0xFFFFFFFF, 0x12, 0xFFFFFFFF if v else 0
            elif isinstance(v, int):
                raw, t, d = 0xFFFFFFFF, 0x10, v
            else:
                raw, t, d = ix(v), 3, ix(v)
            a += struct.pack("<IIIHBBI", 0xFFFFFFFF, ix(k), raw, 8, 0, t, d)
        head = struct.pack("<IIIIHHHHHH", 1, 0xFFFFFFFF, 0xFFFFFFFF, ix(tag), 20, 20, len(attrs), 0, 0, 0)
        body += struct.pack("<HHI", 0x102, 16, 8 + len(head) + len(a)) + head + a
    data, offs = b"", []
    for s in strings:
        offs.append(len(data))
        data += struct.pack("<H", len(s)) + s.encode("utf-16-le") + b"\0\0"
    data += b"\0" * (-len(data) % 4)
    start = 28 + 4 * len(strings)
    sp = struct.pack("<HHIIIIII", 1, 28, start + len(data), len(strings), 0, 0, start, 0)
    sp += struct.pack(f"<{len(offs)}I", *offs) + data
    return struct.pack("<HHI", 3, 8, 8 + len(sp) + len(body)) + sp + body


def lp(b):
    return struct.pack("<I", len(b)) + b


def sign(path, cert):
    """Insert a minimal v2 signing block carrying one certificate."""
    raw = path.read_bytes()
    e = raw.rfind(b"PK\x05\x06")
    cd = struct.unpack_from("<I", raw, e + 16)[0]
    value = lp(lp(lp(lp(b"") + lp(lp(cert)))))
    pair = struct.pack("<QI", 4 + len(value), 0x7109871A) + value
    n = len(pair) + 24
    block = struct.pack("<Q", n) + pair + struct.pack("<Q", n) + b"APK Sig Block 42"
    end = raw[e:e + 16] + struct.pack("<I", cd + len(block)) + raw[e + 20:]
    path.write_bytes(raw[:cd] + block + raw[cd:e] + end)


def make(path, code=1, perms=(), dex=b"dex", cert=b"cert-A", extra=()):
    els = [("manifest", {"package": "com.demo", "versionName": f"{code}.0", "versionCode": code}),
           ("uses-sdk", {"targetSdkVersion": 34})]
    els += [("uses-permission", {"name": "android.permission." + p}) for p in perms]
    els += [("application", {"debuggable": True, "allowBackup": False}), ("service", {"name": ".Open", "exported": True}),
            ("activity", {"name": ".Closed", "exported": False})]
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("AndroidManifest.xml", axml(els))
        z.writestr("classes.dex", dex)
        for name, data in extra:
            z.writestr(name, data)
    sign(path, cert)
    return str(path)


class Audit(Base):
    def test_report(self):
        key = "AIza" + "B" * 35
        apk = make(self.t / "a.apk", perms=["CAMERA", "INTERNET"],
                   dex=b"Lcom/appsflyer/X; https://api.demo.test/v1", extra=[("assets/c.txt", key)])
        r = run("--json", apk)
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual(d["package"], "com.demo")
        self.assertIn("android.permission.CAMERA", d["permissions"])
        self.assertEqual(d["trackers"], ["AppsFlyer"])
        self.assertEqual(d["domains"], ["api.demo.test"])
        self.assertEqual(len(d["exported"]), 1)
        self.assertEqual(d["secrets"][0]["type"], "Google API key")
        self.assertNotIn(key, r.stdout)
        self.assertEqual(d["signers"], [hashlib.sha256(b"cert-A").hexdigest()])
        self.assertIn("debuggable চালু", d["flags"])
        self.assertIn("CAMERA", run(apk).stdout)

    def test_bad_input(self):
        (self.t / "x.apk").write_text("no")
        self.assertEqual(run(str(self.t / "x.apk")).returncode, 2)
        with zipfile.ZipFile(self.t / "y.apk", "w") as z:
            z.writestr("AndroidManifest.xml", b"\x03\x00\x08\x00" + b"\xff" * 40)
        self.assertEqual(run(str(self.t / "y.apk")).returncode, 2)


if __name__ == "__main__":
    unittest.main()
