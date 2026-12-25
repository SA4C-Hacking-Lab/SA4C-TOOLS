import io, os, subprocess, sys, tarfile, tempfile, unittest, zipfile

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-unpack")


class SaUnpack(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def run_tool(self, *args):
        return subprocess.run([sys.executable, TOOL, *args], cwd=self.d,
                              capture_output=True, text=True)

    def zip(self, entries, name="a.zip"):
        with zipfile.ZipFile(os.path.join(self.d, name), "w", zipfile.ZIP_DEFLATED) as z:
            for n, data in entries:
                z.writestr(n, data)
        return name

    def tar(self, name, member, data=b""):
        with tarfile.open(os.path.join(self.d, name), "w:gz") as t:
            member.size = len(data)
            t.addfile(member, io.BytesIO(data))
        return name

    def refused(self, archive, *extra):
        r = self.run_tool("extract", archive, "-d", "out", *extra)
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual(sorted(os.listdir(self.d)), [archive])

    def test_extract_zip(self):
        a = self.zip([("x/y.txt", "hi")])
        self.assertEqual(self.run_tool("extract", a).returncode, 0)
        with open(os.path.join(self.d, "a", "x", "y.txt")) as f:
            self.assertEqual(f.read(), "hi")

    def test_extract_tar(self):
        a = self.tar("b.tar.gz", tarfile.TarInfo("f"), b"data")
        self.assertEqual(self.run_tool("extract", a).returncode, 0)
        self.assertTrue(os.path.isfile(os.path.join(self.d, "b", "f")))

    def test_list_and_check(self):
        a = self.zip([("f", "1")])
        self.assertIn("f", self.run_tool("list", a).stdout)
        self.assertEqual(self.run_tool("check", a).returncode, 0)

    def test_traversal(self):
        self.refused(self.zip([("ok", "1"), ("../evil", "2")]))

    def test_absolute(self):
        self.refused(self.tar("t.tgz", tarfile.TarInfo("/etc/evil")))

    def test_symlink(self):
        m = tarfile.TarInfo("l")
        m.type, m.linkname = tarfile.SYMTYPE, "/etc"
        self.refused(self.tar("t.tgz", m))

    def test_size_limit(self):
        self.refused(self.zip([("big", b"0" * (2 << 20))]), "--max-mb", "1")

    def test_file_limit(self):
        self.refused(self.zip([("a", ""), ("b", "")]), "--max-files", "1")

    def test_escape_sequence_name(self):
        self.refused(self.tar("t.tgz", tarfile.TarInfo("a\x1b[31m")))

    def test_damaged(self):
        with open(os.path.join(self.d, "bad.zip"), "wb") as f:
            f.write(b"not an archive" * 100)
        self.refused("bad.zip")

    def test_never_overwrites(self):
        a = self.zip([("f", "new")])
        os.mkdir(os.path.join(self.d, "out"))
        with open(os.path.join(self.d, "out", "f"), "w") as f:
            f.write("old")
        self.assertEqual(self.run_tool("extract", a, "-d", "out").returncode, 1)
        with open(os.path.join(self.d, "out", "f")) as f:
            self.assertEqual(f.read(), "old")

    def test_usage(self):
        self.assertEqual(self.run_tool("--help").returncode, 0)
        self.assertEqual(self.run_tool("list", "missing").returncode, 2)


if __name__ == "__main__":
    unittest.main()
