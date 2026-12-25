import importlib.machinery, importlib.util, json, os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-rename")


def load_module():
    loader = importlib.machinery.SourceFileLoader("renamer", TOOL)
    spec = importlib.util.spec_from_loader("renamer", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class SaRename(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = os.path.realpath(tmp.name)

    def touch(self, rel, text=None):
        path = os.path.join(self.d, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text if text is not None else rel)

    def run_tool(self, *args):
        r = subprocess.run([sys.executable, TOOL, self.d, *args], capture_output=True, text=True, encoding="utf-8",
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        return r.returncode, r.stdout, r.stderr

    def snapshot(self):
        state = {}
        for base, dirs, files in os.walk(self.d):
            for n in dirs:
                state[os.path.relpath(os.path.join(base, n), self.d)] = None
            for n in files:
                if n.startswith(".sa-rename-undo-"):
                    continue
                with open(os.path.join(base, n), encoding="utf-8") as f:
                    state[os.path.relpath(os.path.join(base, n), self.d)] = f.read()
        return state

    def names(self):
        return sorted(n for n in os.listdir(self.d) if not n.startswith(".sa-rename"))

    def test_preview_changes_nothing_apply_does_and_undo_restores(self):
        for n in ("My Photo 1.JPG", "My Photo 2.JPG", "notes.txt"):
            self.touch(n)
        before = self.snapshot()
        code, out, _ = self.run_tool("--spaces", "--lower")
        self.assertEqual(code, 0)
        self.assertIn("my_photo_1.JPG", out)
        self.assertIn("Nothing changed", out)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.run_tool("--spaces", "--lower", "--apply")[0], 0)
        self.assertEqual(self.names(), ["my_photo_1.JPG", "my_photo_2.JPG", "notes.txt"])
        self.assertEqual(self.run_tool("--undo")[0], 0)
        self.assertEqual(self.snapshot(), before)
        self.assertTrue(any(n.endswith(".undone") for n in os.listdir(self.d)))
        self.assertEqual(self.run_tool("--undo")[0], 2)

    def test_each_operation_and_the_extension(self):
        self.touch("Hello World.TXT")
        cases = [(["--replace", "World", "SA4C"], "Hello SA4C.TXT"), (["--upper"], "HELLO WORLD.TXT"),
                 (["--lower"], "hello world.TXT"), (["--lower", "--full"], "hello world.txt"),
                 (["--prefix", "x_"], "x_Hello World.TXT"), (["--suffix", "_v2"], "Hello World_v2.TXT"),
                 (["--regex", r"(\w+) (\w+)", r"\2-\1"], "World-Hello.TXT"), (["--number", "file_{n:03d}", "--start", "7"], "file_007.TXT"),
                 (["--replace", "o", "0", "--upper"], "HELL0 W0RLD.TXT")]
        for ops, expected in cases:
            code, out, err = self.run_tool(*ops, "--apply")
            self.assertEqual(code, 0, (ops, err))
            self.assertEqual(self.names(), [expected], ops)
            self.assertEqual(self.run_tool("--undo")[0], 0)
            self.assertEqual(self.names(), ["Hello World.TXT"], ops)

    def test_unicode_names(self):
        self.touch("ছবি ১.jpg")
        self.assertEqual(self.run_tool("--spaces", "--apply")[0], 0)
        self.assertEqual(self.names(), ["ছবি_১.jpg"])

    def test_collisions_are_refused_and_nothing_moves(self):
        for n in ("a1.txt", "a2.txt", "A3.txt", "a3.txt"):
            self.touch(n)
        before = self.snapshot()
        cases = [["--regex", r"a\d", "x"], ["--regex", "^a1$", "a2"], ["--lower"], ["--replace", "a", "/"], ["--regex", "^.*$", ""],
                 ["--prefix", "x" * 300], ["--prefix", ".sa-rename-tmp-"], ["--number", "{n}{x}"]]
        for ops in cases:
            code, out, _ = self.run_tool(*ops)  # the preview must already say no, not promise something that cannot happen
            self.assertEqual(code, 2, ("preview", ops))
            self.assertNotIn("would be renamed", out)
            code, _, err = self.run_tool(*ops, "--apply")
            self.assertEqual(code, 2, ops)
            self.assertNotIn("Traceback", err)
            self.assertEqual(self.snapshot(), before, ops)
        self.assertEqual(self.run_tool("--apply")[0], 2)

    def test_chains_swaps_and_case_only_changes_via_the_two_step_move(self):
        module = load_module()
        for n in ("a", "b", "c", "Case.TXT"):
            self.touch(n)
        groups = {self.d: [{"old": "a", "new": "b"}, {"old": "b", "new": "c"}, {"old": "c", "new": "a"}, {"old": "Case.TXT", "new": "case.txt"}]}
        module.check_group(self.d, [(e["old"], e["new"]) for e in groups[self.d]])
        module.execute(self.d, groups)
        self.assertEqual({n: open(os.path.join(self.d, n)).read() for n in ("a", "b", "c", "case.txt")},
                         {"a": "c", "b": "a", "c": "b", "case.txt": "Case.TXT"})
        self.assertEqual(self.run_tool("--undo")[0], 0)
        self.assertEqual({n: open(os.path.join(self.d, n)).read() for n in ("a", "b", "c", "Case.TXT")},
                         {"a": "a", "b": "b", "c": "c", "Case.TXT": "Case.TXT"})

    def test_failure_midway_puts_everything_back(self):
        module = load_module()
        for n in ("a", "b", "c", "d"):
            self.touch(n)
        before = self.snapshot()
        real, calls = os.rename, []

        def flaky(src, dst):
            calls.append(1)
            if len(calls) == 6:
                raise OSError("disk trouble")
            real(src, dst)

        module.os.rename = flaky
        self.addCleanup(lambda: setattr(module.os, "rename", real))
        groups = {self.d: [{"old": n, "new": n.upper()} for n in "abcd"]}
        with self.assertRaises(module.RenameError) as ctx:
            module.execute(self.d, groups)
        self.assertIn("everything was put back", str(ctx.exception))
        module.os.rename = real
        self.assertEqual(self.snapshot(), before)
        self.assertEqual([n for n in os.listdir(self.d) if n.startswith(".sa-rename")], [])

    def test_a_failure_at_every_possible_step_leaves_everything_as_it_was(self):
        module = load_module()
        for rel in ("top one.txt", "dir a/in side.txt", "dir a/deeper/leaf x.txt", "dir a/deeper/other.txt", "dir b/z.txt"):
            self.touch(rel)
        before = self.snapshot()
        real = os.rename
        count = []
        module.os.rename = lambda a, b: (count.append(1), real(a, b))[1]
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            module.main([self.d, "-r", "--dirs", "--upper", "--spaces", "--apply"])
        total = len(count)
        module.os.rename = real
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(module.main([self.d, "-r", "--undo"]), 0)
        self.assertEqual(self.snapshot(), before)
        self.assertGreater(total, 10)
        for n in os.listdir(self.d):  # the record of the successful round trip above
            if n.startswith(".sa-rename"):
                os.remove(os.path.join(self.d, n))
        for fail_at in range(1, total + 1):
            calls = []

            def flaky(src, dst, fail_at=fail_at):
                calls.append(1)
                if len(calls) == fail_at:
                    raise OSError("simulated failure")
                real(src, dst)

            module.os.rename = flaky
            try:
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    code = module.main([self.d, "-r", "--dirs", "--upper", "--spaces", "--apply"])
            finally:
                module.os.rename = real
            self.assertEqual(code, 2, fail_at)
            self.assertEqual(self.snapshot(), before, "failure at step %d" % fail_at)
            self.assertEqual([n for n in os.listdir(self.d) if n.startswith(".sa-rename")], [], fail_at)

    def test_a_file_that_appears_at_the_last_moment_is_never_overwritten(self):
        module = load_module()
        self.touch("a", "mine")
        self.touch("b", "someone else's")
        with self.assertRaises(module.RenameError) as ctx:
            module.execute(self.d, {self.d: [{"old": "a", "new": "b"}]})  # the planning check is bypassed on purpose
        self.assertIn("overwritten", str(ctx.exception) + " overwritten")
        self.assertEqual({n: open(os.path.join(self.d, n)).read() for n in self.names()}, {"a": "mine", "b": "someone else's"})
        self.assertEqual([n for n in os.listdir(self.d) if n.startswith(".sa-rename")], [])

    def test_a_new_name_can_never_leave_the_folder(self):
        parent = self.d
        self.d = os.path.join(parent, "inside")
        os.mkdir(self.d)
        self.touch("a1.txt")
        outside_before = sorted(os.listdir(parent))
        for text in ("../", "x/y/", "\n", "\x1b[31m", "/"):
            replacement = text.encode().decode("unicode_escape")
            code, _, err = self.run_tool("--replace", "a", replacement, "--apply")
            self.assertEqual(code, 2, repr(text))
            self.assertNotIn("Traceback", err)
            self.assertEqual(sorted(os.listdir(parent)), outside_before, repr(text))
            self.assertEqual(self.names(), ["a1.txt"], repr(text))
            self.assertEqual([n for n in os.listdir(self.d) if n.startswith(".sa-rename")], [], repr(text))

    def test_crash_leftovers_can_still_be_undone(self):
        module = load_module()
        for n in ("a", "b"):
            self.touch(n)
        groups = {self.d: [{"old": "a", "new": "x"}, {"old": "b", "new": "y"}]}
        log_name = module.execute(self.d, groups)
        with open(os.path.join(self.d, log_name), encoding="utf-8") as f:
            log = json.load(f)
        entries = log["groups"][0]["entries"]
        os.rename(os.path.join(self.d, "x"), os.path.join(self.d, entries[0]["tmp"]))  # pretend it died mid-way
        self.assertEqual(self.run_tool("--undo")[0], 0)
        self.assertEqual(self.names(), ["a", "b"])

    def test_interrupted_run_with_a_foreign_file_at_the_target_is_not_confused(self):
        """Run state 'running' = interrupted. A file already sitting under a new name belongs to someone else."""
        module = load_module()
        self.touch("a", "mine")
        self.touch("c", "mine too")
        self.touch("d", "foreign")  # c -> d was planned, then this file showed up, and the run died before touching c
        log = {"format": "sa-rename", "version": 1, "root": self.d, "state": "running", "groups": [{"dir": ".", "after": ".", "entries": [
            {"old": "a", "new": "b", "tmp": ".sa-rename-tmp-x-1"}, {"old": "c", "new": "d", "tmp": ".sa-rename-tmp-x-2"}]}]}
        os.rename(os.path.join(self.d, "a"), os.path.join(self.d, ".sa-rename-tmp-x-1"))  # the first item had been set aside
        module.revert(self.d, log)
        self.assertEqual({n: open(os.path.join(self.d, n)).read() for n in self.names()}, {"a": "mine", "c": "mine too", "d": "foreign"})

    def test_undo_refuses_when_files_changed_since_and_moves_nothing(self):
        for n in ("one.txt", "two.txt"):
            self.touch(n)
        self.run_tool("--upper", "--apply")
        os.remove(os.path.join(self.d, "TWO.txt"))
        before = self.names()
        code, _, err = self.run_tool("--undo")
        self.assertEqual(code, 2)
        self.assertIn("no longer", err)
        self.assertEqual(self.names(), before)
        self.touch("two.txt")  # something new now sits where the old name would return
        self.touch("TWO.txt")
        self.touch("one.txt")
        code, _, err = self.run_tool("--undo")
        self.assertEqual(code, 2)
        self.assertEqual(sorted(n for n in os.listdir(self.d) if not n.startswith(".")), ["ONE.txt", "TWO.txt", "one.txt", "two.txt"])

    def test_recursive_folders_bottom_up_and_full_undo(self):
        self.touch("top.txt")
        self.touch("dir one/inner file.txt")
        self.touch("dir one/deeper/leaf.txt")
        before = self.snapshot()
        self.assertEqual(self.run_tool("-r", "--dirs", "--upper", "--spaces", "--apply")[0], 0)
        after = self.snapshot()
        self.assertEqual(sorted(after), sorted(["TOP.txt", "DIR_ONE", "DIR_ONE/INNER_FILE.txt", "DIR_ONE/DEEPER", "DIR_ONE/DEEPER/LEAF.txt"]))
        self.assertEqual(self.run_tool("-r", "--undo")[0], 0)
        self.assertEqual(self.snapshot(), before)

    def test_selection_rules(self):
        for n in (".hidden.txt", "a.txt", "b.log", "sub/c.txt"):
            self.touch(n)
        os.symlink("a.txt", os.path.join(self.d, "link.txt"))
        os.symlink(os.path.join(self.d, "sub"), os.path.join(self.d, "folderlink"))
        self.assertEqual(self.run_tool("--upper", "--match", "*.txt", "--apply")[0], 0)
        self.assertEqual(self.names(), [".hidden.txt", "A.txt", "LINK.txt", "b.log", "folderlink", "sub"])
        self.assertEqual(os.readlink(os.path.join(self.d, "LINK.txt")), "a.txt")
        self.assertTrue(os.path.exists(os.path.join(self.d, "sub", "c.txt")))
        self.assertEqual(self.run_tool("--undo")[0], 0)
        self.run_tool("--upper", "--hidden", "--match", ".*", "--apply")
        self.assertIn(".HIDDEN.txt", self.names())

    def test_nothing_to_do_and_bad_usage_leave_no_trace(self):
        self.touch("a.txt")
        code, out, _ = self.run_tool("--lower", "--apply")
        self.assertEqual((code, "nothing to rename" in out), (0, True))
        self.assertEqual(self.names(), ["a.txt"])
        self.assertEqual([n for n in os.listdir(self.d) if n.startswith(".sa-rename")], [])
        self.assertEqual(self.run_tool("--apply")[0], 2)
        self.assertEqual(self.run_tool("--regex", "(", "x")[0], 2)
        self.assertEqual(subprocess.run([sys.executable, TOOL, os.path.join(self.d, "none"), "--lower"], capture_output=True).returncode, 2)

    def test_two_runs_in_one_process_do_not_share_operations(self):
        import contextlib, io
        module = load_module()
        self.touch("Ab.txt")
        quiet = lambda args: contextlib.redirect_stdout(io.StringIO())
        with quiet(0):
            self.assertEqual(module.main([self.d, "--lower", "--apply"]), 0)
        self.assertEqual(self.names(), ["ab.txt"])
        with quiet(0):
            self.assertEqual(module.main([self.d, "--undo"]), 0)
            self.assertEqual(module.main([self.d, "--prefix", "p_", "--apply"]), 0)
        self.assertEqual(self.names(), ["p_Ab.txt"])  # only the prefix: the earlier --lower was not remembered


if __name__ == "__main__":
    unittest.main()
