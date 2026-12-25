import json, os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-snapdir")


class SaSnapdir(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = os.path.realpath(tmp.name)
        self.src = os.path.join(self.d, "src")
        self.repo = os.path.join(self.d, "repo")
        os.mkdir(self.src)

    def put(self, rel, data=b"data", mode=0o644):
        path = os.path.join(self.src, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data if isinstance(data, bytes) else data.encode("utf-8"))
        os.chmod(path, mode)
        return path

    def run_tool(self, *args):
        return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, encoding="utf-8",
                              env=dict(os.environ, PYTHONIOENCODING="utf-8"))

    def backup(self, *extra):
        r = self.run_tool("backup", self.src, self.repo, *extra)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r

    def snaps(self):
        folder = os.path.join(self.repo, "snapshots")
        return sorted(os.listdir(folder)) if os.path.isdir(folder) else []

    def objects(self):
        return sorted(f for _, _, fs in os.walk(os.path.join(self.repo, "objects")) for f in fs)

    def tree(self, root):
        out = {}
        for base, _, files in os.walk(root):
            for f in files:
                p = os.path.join(base, f)
                with open(p, "rb") as fh:
                    out[os.path.relpath(p, root)] = (fh.read(), os.stat(p).st_mode & 0o777, os.stat(p).st_mtime_ns)
        return out

    def test_backup_restore_round_trip(self):
        self.put("a.txt", "one")
        self.put("sub/বাংলা নথি.txt", "two")
        self.put("sub/deep/run.sh", "#!/bin/sh\n", 0o755)
        self.put("empty", b"")
        self.backup()
        target = os.path.join(self.d, "out")
        r = self.run_tool("restore", self.repo, "latest", target)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.tree(target), self.tree(self.src))
        self.assertEqual(os.listdir(self.d).count("out"), 1)

    def test_incremental_and_no_change(self):
        self.put("a", "A" * 1000)
        self.put("b", "B" * 1000)
        self.backup()
        before = (self.snaps(), self.objects())
        r = self.backup()
        self.assertIn("no changes", r.stdout)
        self.assertEqual((self.snaps(), self.objects()), before)
        self.put("b", "changed")
        r = self.backup()
        self.assertIn("1 unchanged, 1 new", r.stdout)
        self.assertEqual(len(self.objects()), 3)
        self.put("c", "A" * 1000)  # same content as a: stored once
        self.backup()
        self.assertEqual(len(self.objects()), 3)
        self.assertEqual(len(self.snaps()), 3)

    def test_same_second_snapshots_get_distinct_names_in_order(self):
        for i in range(12):
            self.put("f", "v%d" % i)
            self.backup("--force")
        names = self.run_tool("list", self.repo).stdout.splitlines()
        self.assertEqual(len(names), 12)
        self.assertEqual(len(set(n.split()[0] for n in names)), 12)
        self.put("f", "last")
        self.backup()
        target = os.path.join(self.d, "o")
        self.run_tool("restore", self.repo, "latest", target)
        with open(os.path.join(target, "f")) as fh:
            self.assertEqual(fh.read(), "last")

    def test_old_snapshot_restores_old_content(self):
        self.put("f", "old")
        self.backup()
        first = self.snaps()[0][:-5]
        self.put("f", "new content")
        self.backup()
        target = os.path.join(self.d, "o")
        self.assertEqual(self.run_tool("restore", self.repo, first, target).returncode, 0)
        with open(os.path.join(target, "f")) as fh:
            self.assertEqual(fh.read(), "old")

    def test_hash_shortcut_limit_is_real_and_verify_flag_fixes_it(self):
        path = self.put("f", "AAAA")
        stat = os.stat(path)
        self.backup()
        with open(path, "wb") as fh:
            fh.write(b"BBBB")
        os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))  # same size, same date
        self.assertIn("no changes", self.backup().stdout)
        self.assertNotIn("no changes", self.backup("--verify").stdout)

    def test_restore_partial_path_and_refusals(self):
        self.put("keep/a", "a")
        self.put("keep/b", "b")
        self.put("other", "o")
        self.backup()
        target = os.path.join(self.d, "p")
        self.assertEqual(self.run_tool("restore", self.repo, "latest", target, "--path", "keep").returncode, 0)
        self.assertEqual(sorted(self.tree(target)), ["keep/a", "keep/b"])
        self.assertEqual(self.run_tool("restore", self.repo, "latest", target).returncode, 2)  # not empty
        self.assertEqual(self.run_tool("restore", self.repo, "latest", os.path.join(self.d, "q"), "--path", "zzz").returncode, 2)
        self.assertEqual(self.run_tool("restore", self.repo, "nonsense", os.path.join(self.d, "q")).returncode, 2)
        self.assertFalse(os.path.exists(os.path.join(self.d, "q")))

    def test_corrupted_data_is_caught_and_leaves_nothing_behind(self):
        self.put("a", "A" * 500)
        self.put("z", "Z" * 500)
        self.backup()
        victim = [o for base, _, fs in os.walk(os.path.join(self.repo, "objects")) for o in fs][0]
        for base, _, fs in os.walk(os.path.join(self.repo, "objects")):
            if victim in fs:
                with open(os.path.join(base, victim), "r+b") as fh:
                    fh.write(b"X")  # same size, wrong content
        target = os.path.join(self.d, "o")
        r = self.run_tool("restore", self.repo, "latest", target)
        self.assertEqual(r.returncode, 2)
        self.assertIn("damaged", r.stderr)
        self.assertEqual(sorted(os.listdir(self.d)), ["repo", "src"])

    def test_verify_finds_missing_and_short_objects(self):
        self.put("a", "A" * 100)
        self.put("b", "B" * 100)
        self.backup()
        self.assertEqual(self.run_tool("verify", self.repo).returncode, 0)
        paths = [os.path.join(base, f) for base, _, fs in os.walk(os.path.join(self.repo, "objects")) for f in fs]
        os.remove(paths[0])
        with open(paths[1], "wb") as fh:
            fh.write(b"short")
        r = self.run_tool("verify", self.repo)
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing", r.stdout)
        self.assertIn("wrong size", r.stdout)

    def test_prune_dry_run_then_real(self):
        for i in range(4):
            self.put("f%d" % i, "unique%d" % i)  # each snapshot adds one file
            self.put("shared", "shared content")
            self.backup()
        before = (self.snaps(), self.objects())
        r = self.run_tool("prune", self.repo, "--keep", "2")
        self.assertEqual((r.returncode, (self.snaps(), self.objects())), (0, before))
        self.assertIn("would remove 2 snapshot", r.stdout)
        self.assertEqual(self.run_tool("prune", self.repo, "--keep", "2", "--yes").returncode, 0)
        self.assertEqual(len(self.snaps()), 2)
        self.assertEqual(self.run_tool("verify", self.repo).returncode, 0)
        target = os.path.join(self.d, "o")
        self.assertEqual(self.run_tool("restore", self.repo, "latest", target).returncode, 0)
        self.assertEqual(self.tree(target).keys(), self.tree(self.src).keys())
        self.assertEqual(self.run_tool("prune", self.repo, "--keep", "0").returncode, 2)

    def test_prune_refuses_when_a_kept_snapshot_is_damaged(self):
        for i in range(3):
            self.put("f", "v%d" % i)
            self.backup()
        newest = os.path.join(self.repo, "snapshots", self.snaps()[-1])
        with open(newest, "w") as fh:
            fh.write("{broken")
        before = self.objects()
        self.assertEqual(self.run_tool("prune", self.repo, "--keep", "1", "--yes").returncode, 2)
        self.assertEqual((len(self.snaps()), self.objects()), (3, before))

    def test_lock_and_destination_rules(self):
        self.put("a")
        self.backup()
        open(os.path.join(self.repo, "lock"), "w").close()
        before = self.objects()
        self.assertEqual(self.run_tool("backup", self.src, self.repo, "--force").returncode, 2)
        self.assertEqual(self.run_tool("prune", self.repo, "--keep", "1", "--yes").returncode, 2)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "lock")))
        self.assertEqual(self.objects(), before)
        stranger = os.path.join(self.d, "stranger")
        os.mkdir(stranger)
        with open(os.path.join(stranger, "mine.txt"), "w") as fh:
            fh.write("precious")
        self.assertEqual(self.run_tool("backup", self.src, stranger).returncode, 2)
        self.assertEqual(os.listdir(stranger), ["mine.txt"])

    def test_backup_folder_inside_source_is_not_backed_up_into_itself(self):
        self.put("a", "A")
        inner = os.path.join(self.src, "backups")
        self.assertEqual(self.run_tool("backup", self.src, inner).returncode, 0)
        self.assertEqual(self.run_tool("backup", self.src, inner, "--force").returncode, 0)
        files = self.run_tool("show", inner).stdout
        self.assertIn("a", files)
        self.assertNotIn("backups", files)
        self.assertEqual(self.run_tool("backup", os.path.join(inner, "objects"), inner).returncode, 2)

    def test_links_special_files_and_excludes_are_skipped_and_reported(self):
        self.put("real", "R")
        self.put("skip.log", "L")
        self.put("cache/x", "C")
        os.symlink("/etc/hostname", os.path.join(self.src, "link"))
        os.symlink(self.d, os.path.join(self.src, "dirlink"))
        os.mkfifo(os.path.join(self.src, "pipe"))
        r = self.backup("-x", "*.log", "-x", "cache")
        self.assertIn("skipped: link (link)", r.stderr)
        self.assertIn("skipped: dirlink (link)", r.stderr)
        self.assertIn("pipe (special file)", r.stderr)
        self.assertEqual(self.run_tool("show", self.repo).stdout.split()[1::2], ["real"])

    def test_tampered_manifest_cannot_write_outside(self):
        self.put("a", "A")
        self.backup()
        path = os.path.join(self.repo, "snapshots", self.snaps()[0])
        with open(path) as fh:
            data = json.load(fh)
        entry = next(iter(data["files"].values()))
        for bad in ("../escape", "/abs/path", "a/../../x", "", "a//b", "..", "x\\y"):
            data["files"] = {bad: entry}
            with open(path, "w") as fh:
                json.dump(data, fh)
            target = os.path.join(self.d, "t")
            r = self.run_tool("restore", self.repo, "latest", target)
            self.assertEqual(r.returncode, 2, bad)
            self.assertNotIn("Traceback", r.stderr)
            self.assertEqual(sorted(os.listdir(self.d)), ["repo", "src"], bad)

    def test_a_hash_with_a_trailing_newline_is_not_a_valid_hash(self):
        self.put("a", "A")
        self.backup()
        path = os.path.join(self.repo, "snapshots", self.snaps()[0])
        with open(path) as fh:
            data = json.load(fh)
        for entry in data["files"].values():
            entry["sha256"] += "\n"
        with open(path, "w") as fh:
            json.dump(data, fh)
        r = self.run_tool("restore", self.repo, "latest", os.path.join(self.d, "t"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("damaged", r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.d, "t")))

    def test_a_file_that_only_resembles_a_snapshot_name_is_not_listed(self):
        import shutil
        self.put("a", "A")
        self.backup()
        real = os.path.join(self.repo, "snapshots", self.snaps()[0])
        shutil.copy(real, real[:-5] + "\n.json")
        self.assertEqual(len(self.run_tool("list", self.repo).stdout.splitlines()), 1)

    def test_damaged_previous_snapshot_does_not_block_new_backups(self):
        self.put("a", "A")
        self.backup()
        with open(os.path.join(self.repo, "snapshots", self.snaps()[0]), "w") as fh:
            fh.write("")
        r = self.run_tool("backup", self.src, self.repo)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("warning", r.stderr)
        self.assertEqual(len(self.snaps()), 2)

    def test_bad_inputs(self):
        self.assertEqual(self.run_tool("backup", os.path.join(self.d, "none"), self.repo).returncode, 2)
        self.assertFalse(os.path.exists(self.repo))
        self.assertEqual(self.run_tool("list", self.d).returncode, 2)
        self.assertEqual(self.run_tool("restore", self.d, "latest", os.path.join(self.d, "o")).returncode, 2)


if __name__ == "__main__":
    unittest.main()
