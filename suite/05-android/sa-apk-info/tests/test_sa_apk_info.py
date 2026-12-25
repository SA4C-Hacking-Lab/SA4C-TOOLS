import json, os, struct, subprocess, sys, tempfile, unittest, zipfile

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-apk-info")
ANDROID = "http://schemas.android.com/apk/res/android"


def pool(strings, utf8=False):
    blobs = []
    for s in strings:
        if utf8:
            raw = s.encode("utf-8")
            blobs.append(bytes([len(s), len(raw)]) + raw + b"\0")
        else:
            blobs.append(struct.pack("<H", len(s)) + s.encode("utf-16-le") + b"\0\0")
    offsets, body = [], b""
    for b in blobs:
        offsets.append(len(body))
        body += b
    body += b"\0" * (-len(body) % 4)
    start = 28 + 4 * len(strings)
    size = start + len(body)
    head = struct.pack("<HHIIIIII", 1, 28, size, len(strings), 0, 0x100 if utf8 else 0, start, 0)
    return head + b"".join(struct.pack("<I", o) for o in offsets) + body


def manifest(tree, utf8=False, resmap=None, hide_names=False):
    """tree: (tag, {attr: value}, [children]). Values: str, int, bool."""
    strings = [""]

    def index(text):
        if text not in strings:
            strings.append(text)
        return strings.index(text)

    ids = {"label": 0x01010001, "name": 0x01010003, "exported": 0x01010010, "versionCode": 0x0101021B,
           "versionName": 0x0101021C, "minSdkVersion": 0x0101020C, "targetSdkVersion": 0x01010270,
           "debuggable": 0x0101000F}
    body = []

    def walk(node):
        tag, attrs, kids = node
        packed = b""
        for key, value in attrs.items():
            name = index("x_" + key if hide_names and key in ids else key)
            if isinstance(value, bool):
                raw, vtype, data = 0xFFFFFFFF, 0x12, 0xFFFFFFFF if value else 0
            elif isinstance(value, int):
                raw, vtype, data = 0xFFFFFFFF, 0x10, value & 0xFFFFFFFF
            else:
                raw, vtype, data = index(value), 0x03, index(value)
            packed += struct.pack("<IIIHBBI", 0xFFFFFFFF, name, raw, 8, 0, vtype, data)
        node_name = index(tag)
        body.append(struct.pack("<HHIIIIIHHHHHH", 0x102, 16, 36 + len(packed), 1, 0xFFFFFFFF, 0xFFFFFFFF,
                                node_name, 20, 20, len(attrs), 0, 0, 0) + packed)
        for kid in kids:
            walk(kid)
        body.append(struct.pack("<HHIIIII", 0x103, 16, 24, 1, 0xFFFFFFFF, 0xFFFFFFFF, node_name))

    walk(tree)
    table = pool(strings, utf8)
    extra = b""
    if hide_names:
        ids_list = [ids.get(s[2:], 0) if s.startswith("x_") else 0 for s in strings]
        extra = struct.pack("<HHI", 0x180, 8, 8 + 4 * len(ids_list)) + b"".join(struct.pack("<I", i) for i in ids_list)
    chunks = table + extra + b"".join(body)
    return struct.pack("<HHI", 3, 8, 8 + len(chunks)) + chunks


TREE = ("manifest", {"package": "com.example.app", "versionCode": 7, "versionName": "1.2"}, [
    ("uses-sdk", {"minSdkVersion": 24, "targetSdkVersion": 33}, []),
    ("uses-permission", {"name": "android.permission.INTERNET"}, []),
    ("uses-permission", {"name": "android.permission.CAMERA"}, []),
    ("application", {"label": "বাংলা অ্যাপ", "debuggable": True}, [
        ("activity", {"name": ".Main"}, [("intent-filter", {}, [("action", {"name": "x"}, [])])]),
        ("activity", {"name": ".Hidden", "exported": False}, [("intent-filter", {}, [])]),
        ("service", {"name": ".Svc", "exported": True, "permission": "p.BIND"}, []),
        ("service", {"name": ".Private"}, []),
        ("provider", {"name": ".Prov"}, [("intent-filter", {}, [])]),
        ("receiver", {"name": ".Rcv", "exported": True}, []),
    ])])


class SaApkInfo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name

    def apk(self, manifest_bytes, extra=(), name="a.apk"):
        path = os.path.join(self.d, name)
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            if manifest_bytes is not None:
                z.writestr("AndroidManifest.xml", manifest_bytes)
            for n in extra:
                z.writestr(n, b"x")
        return path

    def run_tool(self, path, *args):
        r = subprocess.run([sys.executable, "-B", TOOL, path, *args], capture_output=True, text=True,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        return r.returncode, r.stdout, r.stderr

    def info(self, **kw):
        code, out, err = self.run_tool(self.apk(manifest(TREE, **kw), ["META-INF/CERT.RSA", "lib/arm64-v8a/a.so",
                                                                      "classes.dex", "classes2.dex"]), "--json")
        self.assertEqual(code, 0, err)
        return json.loads(out)

    def test_fields(self):
        i = self.info()
        self.assertEqual((i["package"], i["version_name"], i["version_code"]), ("com.example.app", "1.2", 7))
        self.assertEqual((i["min_sdk"], i["target_sdk"], i["label"], i["debuggable"]), (24, 33, "বাংলা অ্যাপ", True))
        self.assertEqual(i["permissions"], ["android.permission.INTERNET", "android.permission.CAMERA"])
        self.assertEqual((i["abis"], i["dex_files"]), (["arm64-v8a"], 2))
        self.assertEqual(i["signing"], {"v1_files": ["META-INF/CERT.RSA"], "v2_plus_block": False, "verified": False})

    def test_reachable_components(self):
        names = {(r["type"], r["name"]) for r in self.info()["reachable"]}
        self.assertEqual(names, {("activity", ".Main"), ("service", ".Svc"), ("receiver", ".Rcv")})
        self.assertEqual(self.info()["components"], {"activity": 2, "service": 2, "provider": 1, "receiver": 1})

    def test_utf8_pool_and_hidden_names(self):
        self.assertEqual(self.info(utf8=True)["package"], "com.example.app")
        hidden = self.info(hide_names=True)
        self.assertEqual((hidden["version_code"], hidden["min_sdk"]), (7, 24))

    def test_misplaced_tags_do_not_crash(self):
        odd = ("manifest", {"package": "p"}, [("activity", {"name": "a"}, [("intent-filter", {}, [])]),
                                              ("application", {}, [("meta-data", {}, [("service", {"name": "s"}, [])])])])
        code, out, err = self.run_tool(self.apk(manifest(odd)), "--json")
        self.assertEqual((code, json.loads(out)["reachable"]), (0, []), err)

    def test_text_output_is_honest_about_signing(self):
        code, out, _ = self.run_tool(self.apk(manifest(TREE)))
        self.assertEqual(code, 0)
        self.assertIn("NOT verified", out)
        self.assertIn("debuggable=true", out)

    def test_signing_block_detected(self):
        path = self.apk(manifest(TREE))
        with open(path, "rb") as f:
            data = f.read()
        eocd = data.rindex(b"PK\x05\x06")
        cd = struct.unpack("<I", data[eocd + 16:eocd + 20])[0]
        block = b"\0" * 8 + b"APK Sig Block 42"
        data = data[:cd] + block + data[cd:eocd] + data[eocd:eocd + 16] + struct.pack("<I", cd + len(block)) + data[eocd + 20:]
        with open(path, "wb") as f:
            f.write(data)
        self.assertTrue(json.loads(self.run_tool(path, "--json")[1])["signing"]["v2_plus_block"])

    def test_damaged_input_is_refused_cleanly(self):
        good = manifest(TREE)
        cases = [None, b"", b"plain text", good[:40], good[:len(good) // 2], good[:8] + b"\xff" * 40,
                 good[:28] + struct.pack("<I", 0xFFFFFFF0) + good[32:],
                 good[:16] + struct.pack("<I", 0x7FFFFFFF) + good[20:]]
        for number, case in enumerate(cases):
            code, _, err = self.run_tool(self.apk(case, name="d.apk"))
            self.assertEqual(code, 1, "case %d" % number)
            self.assertNotIn("Traceback", err)
        with open(os.path.join(self.d, "junk"), "wb") as f:
            f.write(b"not a zip" * 50)
        self.assertEqual(self.run_tool(os.path.join(self.d, "junk"))[0], 1)
        self.assertEqual(self.run_tool(os.path.join(self.d, "missing"))[0], 1)

    def test_huge_manifest_refused(self):
        code, _, err = self.run_tool(self.apk(b"\0" * (21 << 20)))
        self.assertEqual(code, 1)
        self.assertIn("large", err)


if __name__ == "__main__":
    unittest.main()
