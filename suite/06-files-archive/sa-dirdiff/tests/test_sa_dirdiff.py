import importlib.machinery, importlib.util, json, os, subprocess, sys, tempfile, time, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-dirdiff")


def load_module():
    loader = importlib.machinery.SourceFileLoader("dirdiff", TOOL)
    spec = importlib.util.spec_from_loader("dirdiff", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class SaDirdiff(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = os.path.realpath(tmp.name)
        self.a, self.b = os.path.join(self.d, "a"), os.path.join(self.d, "b")
        os.mkdir(self.a)
        os.mkdir(self.b)

    def put(self, root, rel, text="x", mode=0o644, mtime=None):
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(text if isinstance(text, bytes) else text.encode("utf-8"))
        os.chmod(path, mode)
        if mtime is not None:
            os.utime(path, (mtime, mtime))

    def run_tool(self, *args):
        return subprocess.run([sys.executable, TOOL, self.a, self.b, *args], capture_output=True, text=True,
                              encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))

    def report(self, *args):
        r = self.run_tool("--json", *args)
        return r.returncode, json.loads(r.stdout) if r.stdout else {}

    def test_identical_folders(self):
        for root in (self.a, self.b):
            self.put(root, "f.txt", "same")
            self.put(root, "sub/বাংলা.txt", "same")
            os.makedirs(os.path.join(root, "empty"))
        code, rep = self.report()
        self.assertEqual((code, rep["same"], rep["only_a"], rep["only_b"], rep["different"]), (0, 4, [], [], []))

    def test_each_kind_of_difference(self):
        self.put(self.a, "only-a.txt")
        self.put(self.b, "only-b.txt")
        self.put(self.a, "deep/x/only-a-deep.txt")
        self.put(self.a, "chg.txt", "AAAA")
        self.put(self.b, "chg.txt", "BBBB")
        self.put(self.a, "len.txt", "short")
        self.put(self.b, "len.txt", "much longer")
        os.makedirs(os.path.join(self.a, "emptydir"))
        code, rep = self.report()
        self.assertEqual(code, 1)
        self.assertEqual(rep["only_a"], ["deep", "deep/x", "deep/x/only-a-deep.txt", "emptydir", "only-a.txt"])
        self.assertEqual((rep["only_b"], rep["different"]), (["only-b.txt"], ["chg.txt", "len.txt"]))

    def test_same_size_different_content_is_found_even_when_dates_match(self):
        self.put(self.a, "f", "AAAA", mtime=1_000_000_000)
        self.put(self.b, "f", "BBBB", mtime=1_000_000_000)
        self.assertEqual(self.report()[1]["different"], ["f"])
        self.assertEqual(self.report("--fast")[1]["different"], [])  # the documented limit of --fast

    def test_same_content_different_date_is_the_same(self):
        self.put(self.a, "f", "same", mtime=1_000_000_000)
        self.put(self.b, "f", "same", mtime=1_500_000_000)
        self.assertEqual(self.report()[0], 0)
        self.assertEqual(self.report("--fast")[1]["different"], ["f"])

    def test_difference_in_the_last_byte_of_a_big_file(self):
        big = b"0123456789" * 300000
        self.put(self.a, "big.bin", big)
        self.put(self.b, "big.bin", big[:-1] + b"X")
        self.assertEqual(self.report()[1]["different"], ["big.bin"])

    def test_types_links_and_exec_bit(self):
        self.put(self.a, "x", "file")
        os.makedirs(os.path.join(self.b, "x"))
        self.put(self.a, "y", "file")
        os.symlink("target", os.path.join(self.b, "y"))
        os.symlink("t1", os.path.join(self.a, "l1"))
        os.symlink("t2", os.path.join(self.b, "l1"))
        os.symlink("same", os.path.join(self.a, "l2"))
        os.symlink("same", os.path.join(self.b, "l2"))
        self.put(self.a, "run", "same", 0o755)
        self.put(self.b, "run", "same", 0o644)
        code, rep = self.report()
        self.assertEqual(sorted(t.split(":")[0] for t in rep["type"]), ["x", "y"])
        self.assertEqual((rep["different"], rep["mode"], rep["same"]), (["l1"], ["run"], 2))

    def test_links_are_never_followed(self):
        outside = os.path.join(self.d, "outside")
        self.put(outside, "secret.txt", "S")
        os.symlink(outside, os.path.join(self.a, "lnk"))
        os.symlink(outside, os.path.join(self.b, "lnk"))
        code, rep = self.report()
        self.assertEqual((code, rep["only_a"], rep["only_b"]), (0, [], []))
        self.assertEqual(rep["same"], 1)

    def test_excludes_and_brief_and_unified(self):
        self.put(self.a, "keep.txt", "line1\nline2\nline3\n")
        self.put(self.b, "keep.txt", "line1\nCHANGED\nline3\n")
        self.put(self.a, "noise.log", "a")
        self.put(self.b, "noise.log", "b")
        self.put(self.a, "bin.dat", b"\0\1\2")
        self.put(self.b, "bin.dat", b"\0\1\3")
        out = self.run_tool("-x", "*.log", "-u").stdout
        self.assertNotIn("noise.log", out)
        self.assertIn("-line2", out)
        self.assertIn("+CHANGED", out)
        self.assertIn("(binary files differ)", out)
        brief = self.run_tool("-q").stdout
        self.assertEqual(len(brief.strip().splitlines()), 1)

    def test_unreadable_folder_is_an_error_not_a_silent_difference(self):
        module = load_module()
        self.put(self.a, "ok.txt")
        self.put(self.b, "ok.txt")
        real = os.walk

        def refusing(top, onerror=None, **kw):
            for item in real(top, **kw):
                yield item
            if onerror and top == self.a:
                onerror(PermissionError(13, "Permission denied", os.path.join(self.a, "locked")))

        module.os.walk = refusing
        self.addCleanup(lambda: setattr(module.os, "walk", real))
        import contextlib, io
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(module.main([self.a, self.b]), 2)
        self.assertIn("cannot read", err.getvalue())


    def test_cutting_the_output_short_with_head_prints_no_error_text(self):
        for i in range(3000):  # well over the 64 KB a pipe can hold, so the reader really has to hang up early
            self.put(self.a, "file-with-a-fairly-long-name-%05d-xxxxxxxxxxxxxxxxxxxx.txt" % i)
        r = subprocess.run(["sh", "-c", "%s %s %s %s | head -1 2>&1" % (sys.executable, TOOL, self.a, self.b)], capture_output=True, text=True)
        self.assertEqual((r.stdout.strip() != "", r.stderr), (True, ""))

    def test_changes_nothing_and_handles_errors(self):
        self.put(self.a, "f", "A")
        self.put(self.b, "g", "B")

        def state():
            return sorted((os.path.join(b, f), os.stat(os.path.join(b, f)).st_mtime_ns) for b, _, fs in os.walk(self.d) for f in fs)

        before = state()
        self.run_tool("-u")
        self.assertEqual(state(), before)
        self.assertEqual(subprocess.run([sys.executable, TOOL, self.a, os.path.join(self.d, "none")], capture_output=True).returncode, 2)
        self.assertEqual(subprocess.run([sys.executable, TOOL, os.path.join(self.a, "f"), self.b], capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
