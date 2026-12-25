import collections, importlib.machinery, importlib.util, json, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "..", "src", "sa-restore-check")
SNAPDIR = os.path.join(HERE, "..", "..", "sa-snapdir", "src", "sa-snapdir")


def load_module():
    loader = importlib.machinery.SourceFileLoader("restorecheck", TOOL)
    spec = importlib.util.spec_from_loader("restorecheck", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class SaRestoreCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = os.path.realpath(tmp.name)
        self.src, self.repo = os.path.join(self.d, "src"), os.path.join(self.d, "repo")
        os.mkdir(self.src)
        self.put("a.txt", "A" * 300)
        self.put("sub/বাংলা.txt", "B" * 300)
        self.put("run.sh", "#!/bin/sh\n", 0o755)
        subprocess.run([sys.executable, SNAPDIR, "backup", self.src, self.repo], check=True, capture_output=True)

    def put(self, rel, data, mode=0o644):
        path = os.path.join(self.src, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data.encode("utf-8") if isinstance(data, str) else data)
        os.chmod(path, mode)

    def run_tool(self, *args):
        r = subprocess.run([sys.executable, TOOL, self.repo, *args], capture_output=True, text=True, encoding="utf-8",
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        return r.returncode, r.stdout, r.stderr

    def report(self, *args):
        code, out, err = self.run_tool("--json", *args)
        return code, json.loads(out) if out else {}, err

    def objects(self):
        return sorted(os.path.join(b, f) for b, _, fs in os.walk(os.path.join(self.repo, "objects")) for f in fs)

    def snapshot_file(self):
        folder = os.path.join(self.repo, "snapshots")
        return os.path.join(folder, sorted(os.listdir(folder))[-1])

    def tree_state(self):
        state = {}
        for base, _, fs in os.walk(self.repo):
            for f in fs:
                p = os.path.join(base, f)
                with open(p, "rb") as fh:
                    state[p] = fh.read()
        return state

    def test_healthy_backup(self):
        code, rep, _ = self.report()
        self.assertEqual((code, rep["problems"], rep["stored_items_checked"]), (0, [], 3))
        self.assertEqual(list(rep["restored_ok"].values()), [3])
        self.assertIn("BACKUP IS HEALTHY", self.run_tool()[1])

    def test_checking_never_changes_the_backup_and_leaves_no_temp_folder(self):
        before = self.tree_state()
        leftovers = lambda: [n for n in os.listdir(tempfile.gettempdir()) if n.startswith("sa-restore-check-")]
        known = leftovers()
        self.run_tool("--all-objects", "-s", "all")
        self.assertEqual(self.tree_state(), before)
        self.assertEqual(leftovers(), known)

    def test_same_size_corruption_is_found_which_a_size_check_would_miss(self):
        victim = self.objects()[0]
        with open(victim, "r+b") as f:
            f.write(b"X")
        code, rep, _ = self.report()
        self.assertEqual(code, 1)
        self.assertTrue(any("damaged" in p for p in rep["problems"]))
        self.assertTrue(any("cannot restore" in p for p in rep["problems"]))
        self.assertEqual(subprocess.run([sys.executable, SNAPDIR, "verify", self.repo], capture_output=True).returncode, 0)

    def test_missing_and_unreadable_data(self):
        os.remove(self.objects()[0])
        code, rep, _ = self.report("--no-restore")
        self.assertEqual((code, any("missing" in p for p in rep["problems"])), (1, True))

    def test_damaged_and_hostile_manifests(self):
        path = self.snapshot_file()
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        entry = next(iter(data["files"].values()))
        cases = {"hash with trailing newline": dict(data, files={"a": dict(entry, sha256=entry["sha256"] + "\n")}), "broken json": "{nope", "empty": "", "unsafe path": dict(data, files={"../x": entry}),
                 "bad hash": dict(data, files={"a": dict(entry, sha256="zz")}), "bad mode": dict(data, files={"a": dict(entry, mode=511)}),
                 "not a table": dict(data, files=[1])}
        for name, content in cases.items():
            with open(path, "w", encoding="utf-8") as f:
                f.write(content if isinstance(content, str) else json.dumps(content))
            code, rep, err = self.report()
            self.assertEqual(code, 1, name)
            self.assertNotIn("Traceback", err)
            self.assertTrue(any("damaged" in p for p in rep["problems"]), name)

    def test_a_file_that_only_resembles_a_snapshot_name_is_not_a_snapshot(self):
        import shutil
        real = self.snapshot_file()
        shutil.copy(real, os.path.join(self.repo, "snapshots", os.path.basename(real)[:-5] + "\n.json"))
        code, rep, _ = self.report("-s", "all")
        self.assertEqual((code, len(rep["snapshots"])), (0, 1))

    def test_conflicting_paths_only_a_real_write_finds(self):
        path = self.snapshot_file()
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        entry = next(iter(data["files"].values()))
        data["files"] = {"a": entry, "a/b": entry}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        code, rep, _ = self.report()
        self.assertEqual(code, 1)
        self.assertTrue(any("cannot write" in p for p in rep["problems"]))
        self.assertEqual(self.report("--no-restore")[0], 0)

    def test_not_enough_space_is_reported_not_attempted(self):
        module = load_module()
        Usage = collections.namedtuple("Usage", "total used free")
        real = module.shutil.disk_usage
        module.shutil.disk_usage = lambda p: Usage(100, 100, 10)
        self.addCleanup(lambda: setattr(module.shutil, "disk_usage", real))
        problems = []
        done = module.trial_restore(self.repo, "s", {"f": {"sha256": "0" * 64, "size": 10 ** 9, "mode": 0o644}}, self.d, set(), problems)
        self.assertEqual(done, 0)
        self.assertIn("not enough free space", problems[0])
        self.assertEqual(sorted(os.listdir(self.d)), ["repo", "src"])

    def test_bad_write_to_the_device_is_caught_by_reading_back(self):
        module = load_module()
        files = module.read_manifest(self.repo, os.listdir(os.path.join(self.repo, "snapshots"))[0][:-5])
        real = module.shutil.copyfileobj

        def faulty(src, dst, length):
            dst.write(b"the disk wrote this instead")

        module.shutil.copyfileobj = faulty
        self.addCleanup(lambda: setattr(module.shutil, "copyfileobj", real))
        problems = []
        done = module.trial_restore(self.repo, "s", files, self.d, set(), problems)
        self.assertEqual(done, 0)
        self.assertEqual(len(problems), 3)
        self.assertTrue(all("written wrongly" in p for p in problems))

    def test_sample_and_all_snapshots_and_stray_files(self):
        self.put("more.txt", "M" * 50)
        subprocess.run([sys.executable, SNAPDIR, "backup", self.src, self.repo], check=True, capture_output=True)
        code, rep, _ = self.report("--sample", "1", "--no-restore")
        self.assertEqual((code, rep["stored_items_checked"]), (0, 1))
        self.assertEqual(len(self.report("-s", "all")[1]["snapshots"]), 2)
        open(os.path.join(self.repo, "lock"), "w").close()
        self.assertTrue(any("lock" in n for n in self.report()[1]["notes"]))

    def test_unused_data_is_only_a_note_unless_all_objects_and_damaged(self):
        stray = os.path.join(self.repo, "objects", "ab")
        os.makedirs(stray, exist_ok=True)
        name = "ab" + "0" * 62
        with open(os.path.join(stray, name), "wb") as f:
            f.write(b"not matching its name")
        code, rep, _ = self.report()
        self.assertEqual((code, any("belong to no snapshot" in n for n in rep["notes"])), (0, True))
        self.assertEqual(self.report("--all-objects")[0], 1)

    def test_against_live_folder(self):
        self.put("a.txt", "changed!")
        os.remove(os.path.join(self.src, "run.sh"))
        self.put("brand-new.txt", "n")
        code, rep, _ = self.report("--against", self.src)
        change = rep["since_backup"]
        self.assertEqual((code, change["changed"], change["deleted"], change["new"]), (0, ["a.txt"], ["run.sh"], ["brand-new.txt"]))

    def test_errors(self):
        self.assertEqual(subprocess.run([sys.executable, TOOL, self.d], capture_output=True).returncode, 2)
        self.assertEqual(self.run_tool("-s", "no-such")[0], 2)
        self.assertEqual(self.run_tool("--sample", "0")[0], 2)
        empty = os.path.join(self.d, "empty")
        os.mkdir(empty)
        with open(os.path.join(empty, "sa-snapdir.json"), "w") as f:
            json.dump({"format": "sa-snapdir", "version": 1}, f)
        self.assertEqual(subprocess.run([sys.executable, TOOL, empty], capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
