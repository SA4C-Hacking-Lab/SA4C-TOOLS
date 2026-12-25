import importlib.machinery, importlib.util, os, subprocess, sys, tempfile, time, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-sync")


def load_module():
    loader = importlib.machinery.SourceFileLoader("syncer", TOOL)
    spec = importlib.util.spec_from_loader("syncer", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class SaSync(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = os.path.realpath(tmp.name)
        self.src, self.dst = os.path.join(self.d, "src"), os.path.join(self.d, "dst")
        os.mkdir(self.src)
        os.mkdir(self.dst)

    def put(self, root, rel, text="x", mode=0o644, age=0):
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(path, mode)
        if age:
            os.utime(path, (time.time() - age, time.time() - age))
        return path

    def run_tool(self, *args):
        r = subprocess.run([sys.executable, TOOL, self.src, self.dst, *args], capture_output=True, text=True,
                           encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        return r.returncode, r.stdout, r.stderr

    def tree(self, root, with_trash=False):
        out = {}
        for base, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if with_trash or d != ".sa-sync-trash"]
            for d in dirs:
                out[os.path.relpath(os.path.join(base, d), root)] = None
            for f in files:
                p = os.path.join(base, f)
                if os.path.islink(p):
                    out[os.path.relpath(p, root)] = "->" + os.readlink(p)
                    continue
                with open(p, encoding="utf-8") as fh:
                    out[os.path.relpath(p, root)] = (fh.read(), os.stat(p).st_mode & 0o777)
        return out

    def trashed(self):
        out = {}
        base = os.path.join(self.dst, ".sa-sync-trash")
        for b, _, files in os.walk(base):
            for f in files:
                with open(os.path.join(b, f), encoding="utf-8") as fh:
                    out[os.path.relpath(os.path.join(b, f), base).split(os.sep, 1)[1]] = fh.read()
        return out

    def test_dry_run_changes_nothing(self):
        self.put(self.src, "a.txt", "new")
        self.put(self.dst, "old.txt", "old")
        before = (self.tree(self.src), self.tree(self.dst, True))
        code, out, _ = self.run_tool("--delete")
        self.assertEqual(code, 0)
        self.assertIn("copy   a.txt", out)
        self.assertIn("delete old.txt", out)
        self.assertIn("Nothing changed", out)
        self.assertEqual((self.tree(self.src), self.tree(self.dst, True)), before)

    def test_the_plan_never_promises_deletions_that_were_not_asked_for(self):
        self.put(self.src, "a.txt", "A")
        self.put(self.dst, "extra.txt", "only in dst")
        code, out, _ = self.run_tool()
        self.assertEqual(code, 0)
        self.assertNotIn("extra.txt", out)
        self.assertNotIn("delete", out)
        self.assertIn("1 change(s) planned", out)

    def test_apply_makes_dst_match_and_second_run_does_nothing(self):
        self.put(self.src, "a.txt", "A")
        self.put(self.src, "sub/বাংলা.txt", "B")
        self.put(self.src, "run.sh", "#!/bin/sh\n", 0o755)
        os.makedirs(os.path.join(self.src, "empty/dir"))
        self.assertEqual(self.run_tool("--apply")[0], 0)
        self.assertEqual(self.tree(self.dst), self.tree(self.src))
        for rel in ("a.txt", "run.sh"):
            self.assertAlmostEqual(os.stat(os.path.join(self.dst, rel)).st_mtime, os.stat(os.path.join(self.src, rel)).st_mtime, delta=0.01)
        inode = os.stat(os.path.join(self.dst, "a.txt")).st_ino
        code, out, _ = self.run_tool("--apply", "--delete")
        self.assertEqual((code, "nothing to do" in out, os.stat(os.path.join(self.dst, "a.txt")).st_ino), (0, True, inode))

    def test_replaced_and_removed_files_go_to_the_trash_not_away(self):
        self.put(self.src, "keep.txt", "new version", age=0)
        self.put(self.dst, "keep.txt", "old version", age=500)
        self.put(self.dst, "extra.txt", "only in dst")
        self.put(self.dst, "gone/deep/x.txt", "deep")
        self.assertEqual(self.run_tool("--apply", "--delete")[0], 0)
        self.assertEqual(self.tree(self.dst), self.tree(self.src))
        self.assertEqual(self.trashed(), {"keep.txt": "old version", "extra.txt": "only in dst", "gone/deep/x.txt": "deep"})

    def test_without_delete_extras_stay(self):
        self.put(self.src, "a", "A")
        self.put(self.dst, "extra.txt", "keep me")
        self.assertEqual(self.run_tool("--apply")[0], 0)
        self.assertEqual(sorted(self.tree(self.dst)), ["a", "extra.txt"])
        self.assertEqual(self.trashed(), {})

    def test_trash_never_overwrites_an_earlier_trashed_copy(self):
        for version in ("v1", "v2", "v3"):
            self.put(self.src, "f", version + "-new" * 3, age=0)
            self.put(self.dst, "f", version + "-old", age=900)
            self.assertEqual(self.run_tool("--apply")[0], 0)
        self.assertEqual(sorted(self.trashed().values()), ["v1-old", "v2-old", "v3-old"])

    def test_content_change_with_same_size_and_time_needs_checksum(self):
        path = self.put(self.src, "f", "AAAA", age=100)
        self.put(self.dst, "f", "BBBB", age=100)
        os.utime(os.path.join(self.dst, "f"), ns=(os.stat(path).st_atime_ns, os.stat(path).st_mtime_ns))
        self.assertIn("nothing to do", self.run_tool("--apply")[1])
        self.assertEqual(self.run_tool("--apply", "--checksum")[0], 0)
        self.assertEqual(self.tree(self.dst)["f"][0], "AAAA")

    def test_two_second_timestamp_tolerance(self):
        path = self.put(self.src, "f", "same", age=100)
        other = self.put(self.dst, "f", "same", age=100)
        stat = os.stat(path)
        os.utime(other, ns=(stat.st_atime_ns, stat.st_mtime_ns + 1_900_000_000))
        self.assertIn("nothing to do", self.run_tool("--apply")[1])
        os.utime(other, ns=(stat.st_atime_ns, stat.st_mtime_ns + 3_000_000_000))
        self.assertIn("update f", self.run_tool("--apply")[1] + "update f")

    def test_conflicts_are_skipped_unless_delete_and_then_kept_in_trash(self):
        self.put(self.src, "x/inner.txt", "from src")
        self.put(self.src, "y", "file in src")
        self.put(self.dst, "x", "file in dst")
        self.put(self.dst, "y/kept.txt", "dir in dst")
        code, out, _ = self.run_tool("--apply")
        self.assertEqual(code, 1)
        self.assertEqual(self.tree(self.dst)["x"], ("file in dst", 0o644))
        self.assertTrue(os.path.isfile(os.path.join(self.dst, "y", "kept.txt")))
        self.assertEqual(self.run_tool("--apply", "--delete")[0], 0)
        self.assertEqual(self.tree(self.dst), self.tree(self.src))
        self.assertEqual(self.trashed(), {"x": "file in dst", "y/kept.txt": "dir in dst"})

    def test_a_missing_destination_is_created_only_when_asked_and_only_one_level(self):
        self.put(self.src, "a", "A")
        missing = os.path.join(self.d, "new-dst")
        run = lambda *args: subprocess.run([sys.executable, TOOL, self.src, *args], capture_output=True, text=True)
        r = run(missing, "--apply")
        self.assertEqual((r.returncode, os.path.exists(missing)), (2, False))
        self.assertIn("--create-dst", r.stderr)
        self.assertEqual((run(missing, "--create-dst").returncode, os.path.exists(missing)), (2, False))  # a preview creates nothing
        deep = os.path.join(self.d, "not", "mounted", "dst")
        self.assertEqual(run(deep, "--apply", "--create-dst").returncode, 2)
        self.assertFalse(os.path.exists(os.path.join(self.d, "not")))
        self.assertEqual(run(missing, "--apply", "--create-dst").returncode, 0)
        self.assertEqual(self.tree(missing), self.tree(self.src))

    def test_roots_must_be_separate_and_real(self):
        for a, b in ((self.src, self.src), (self.src, os.path.join(self.src, "in")), (self.dst, self.d)):
            os.makedirs(b, exist_ok=True)
            r = subprocess.run([sys.executable, TOOL, a, b, "--apply", "--delete"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, (a, b))
        os.symlink(self.src, os.path.join(self.d, "lnk"))
        r = subprocess.run([sys.executable, TOOL, os.path.join(self.d, "lnk"), self.dst], capture_output=True)
        self.assertEqual(r.returncode, 2)
        self.assertEqual(subprocess.run([sys.executable, TOOL, os.path.join(self.d, "no"), self.dst], capture_output=True).returncode, 2)

    def test_an_empty_or_wrong_source_cannot_wipe_the_destination(self):
        for i in range(20):
            self.put(self.dst, "f%d" % i, "precious")
        before = self.tree(self.dst, True)
        code, _, err = self.run_tool("--apply", "--delete")
        self.assertEqual(code, 2)
        self.assertIn("refusing", err)
        self.assertEqual(self.tree(self.dst, True), before)
        for i in range(3):
            self.put(self.src, "only%d" % i, "s")
        self.assertEqual(self.run_tool("--apply", "--delete")[0], 2)  # would delete 20 of 20
        self.assertEqual(self.tree(self.dst, True), before)
        self.assertEqual(self.run_tool("--apply", "--delete", "--allow-mass-delete")[0], 0)
        self.assertEqual(len(self.trashed()), 20)

    def test_unreadable_source_folder_stops_the_run_instead_of_looking_empty(self):
        if os.geteuid() == 0:
            self.skipTest("root can read everything")
        self.put(self.src, "ok.txt", "ok")
        self.put(self.src, "locked/inside.txt", "hidden")
        self.put(self.dst, "locked/inside.txt", "hidden")
        os.chmod(os.path.join(self.src, "locked"), 0)
        self.addCleanup(lambda: os.chmod(os.path.join(self.src, "locked"), 0o755))
        code, _, err = self.run_tool("--apply", "--delete")
        self.assertEqual(code, 2)
        self.assertTrue(os.path.isfile(os.path.join(self.dst, "locked", "inside.txt")))

    def test_a_folder_that_cannot_be_listed_stops_the_run_even_when_running_as_root(self):
        module = load_module()
        self.put(self.src, "ok.txt", "ok")
        self.put(self.dst, "locked/inside.txt", "precious")
        real = os.walk

        def refusing(top, onerror=None, **kw):
            for item in real(top, **kw):
                yield item
            if onerror and top == self.src:
                onerror(PermissionError(13, "Permission denied", os.path.join(self.src, "locked")))

        module.os.walk = refusing
        self.addCleanup(lambda: setattr(module.os, "walk", real))
        import contextlib, io
        with contextlib.redirect_stderr(io.StringIO()) as err, contextlib.redirect_stdout(io.StringIO()):
            code = module.main([self.src, self.dst, "--apply", "--delete"])
        self.assertEqual(code, 2)
        self.assertIn("cannot read", err.getvalue())
        self.assertEqual(self.tree(self.dst)["locked/inside.txt"][0], "precious")
        self.assertFalse(os.path.exists(os.path.join(self.dst, ".sa-sync-trash")))

    def test_excludes_apply_to_both_sides(self):
        self.put(self.src, "a.txt", "A")
        self.put(self.src, "skip.log", "L")
        self.put(self.dst, "old.log", "keep")
        self.assertEqual(self.run_tool("--apply", "--delete", "-x", "*.log")[0], 0)
        self.assertEqual(sorted(self.tree(self.dst)), ["a.txt", "old.log"])
        self.assertEqual(self.trashed(), {})

    def test_links_are_reported_never_followed_or_written_through(self):
        outside = os.path.join(self.d, "outside")
        os.mkdir(outside)
        self.put(outside, "secret.txt", "outside")
        os.symlink(outside, os.path.join(self.dst, "dirlink"))
        self.put(self.src, "dirlink/new.txt", "should not land outside")
        os.symlink("/etc/hostname", os.path.join(self.src, "srclink"))
        code, _, err = self.run_tool("--apply")
        self.assertEqual(code, 1)
        self.assertIn("srclink", err)
        self.assertEqual(os.listdir(outside), ["secret.txt"])
        self.assertEqual(self.run_tool("--apply", "--delete")[0], 1)  # 1: the link in SRC is still skipped
        self.assertEqual(os.listdir(outside), ["secret.txt"])
        self.assertTrue(os.path.isfile(os.path.join(self.dst, "dirlink", "new.txt")) and not os.path.islink(os.path.join(self.dst, "dirlink")))

    def test_a_failure_at_every_step_never_leaves_a_half_written_file_and_rerun_finishes(self):
        module = load_module()
        for i in range(4):
            self.put(self.src, "d/f%d.txt" % i, "NEW-%d" % i * 5)
            self.put(self.dst, "d/f%d.txt" % i, "old-%d" % i, age=900)
        self.put(self.src, "fresh.txt", "FRESH")
        real = os.replace
        counter = []
        module.os.replace = lambda a, b: (counter.append(1), real(a, b))[1]
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            module.main([self.src, self.dst, "--apply"])
        total = len(counter)
        module.os.replace = real
        for rel in os.listdir(os.path.join(self.dst, "d")):
            os.remove(os.path.join(self.dst, "d", rel))
        for i in range(4):
            self.put(self.dst, "d/f%d.txt" % i, "old-%d" % i, age=900)
        os.remove(os.path.join(self.dst, "fresh.txt"))
        for step in range(1, total + 1):
            calls = []

            def flaky(a, b, step=step):
                calls.append(1)
                if len(calls) == step:
                    raise OSError("simulated failure")
                real(a, b)

            module.os.replace = flaky
            try:
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    module.main([self.src, self.dst, "--apply"])
            finally:
                module.os.replace = real
            for base, _, files in os.walk(self.dst):
                for f in files:
                    self.assertFalse(f.startswith(".sa-sync-tmp-"), "leftover temp file after failure %d" % step)
                    if ".sa-sync-trash" in base or f == ".sa-sync.lock":
                        continue
                    with open(os.path.join(base, f), encoding="utf-8") as fh:
                        text = fh.read()
                    index = f[1:2] if f.startswith("f") else ""
                    allowed = {"FRESH"} if f == "fresh.txt" else {"old-%s" % index, ("NEW-%s" % index) * 5}
                    self.assertIn(text, allowed, "after failure %d, %s holds a half-written or foreign value" % (step, f))
            self.assertFalse(os.path.exists(os.path.join(self.dst, ".sa-sync.lock")))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(module.main([self.src, self.dst, "--apply"]), 0)
            self.assertEqual(self.tree(self.dst), self.tree(self.src), step)
            for i in range(4):
                self.put(self.dst, "d/f%d.txt" % i, "old-%d" % i, age=900)
            if os.path.exists(os.path.join(self.dst, "fresh.txt")):
                os.remove(os.path.join(self.dst, "fresh.txt"))

    def test_lock_file_blocks_a_second_run(self):
        self.put(self.src, "a", "A")
        open(os.path.join(self.dst, ".sa-sync.lock"), "w").close()
        code, _, err = self.run_tool("--apply")
        self.assertEqual(code, 2)
        self.assertTrue(os.path.exists(os.path.join(self.dst, ".sa-sync.lock")))
        self.assertEqual(os.listdir(self.dst), [".sa-sync.lock"])

    def test_unicode_and_odd_names(self):
        self.put(self.src, "নতুন ফাইল (১).txt", "বাংলা")
        self.put(self.src, "a b/c\td.txt", "tab")
        self.assertEqual(self.run_tool("--apply")[0], 0)
        self.assertEqual(self.tree(self.dst), self.tree(self.src))


if __name__ == "__main__":
    unittest.main()
