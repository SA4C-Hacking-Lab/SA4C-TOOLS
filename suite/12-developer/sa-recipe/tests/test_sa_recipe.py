import os, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-recipe")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


class Recipe(Base):
    def setUp(self):
        super().setUp()
        self.env = {**os.environ, "SA_RECIPE_HOME": str(self.t / "r")}

    def sa(self, *a, **kw):
        return run(*a, env=self.env, cwd=self.t, **kw)

    def test_variables_are_not_shell(self):
        self.assertEqual(self.sa("add", "a", "--", "echo", "{{who}}").returncode, 0)
        self.assertEqual(self.sa("run", "a").returncode, 2)
        self.assertNotIn("--- ", self.sa("run", "a", "who=x").stderr)
        r = self.sa("run", "a", "who=$(touch pwned); x", "--yes")
        self.assertIn("$(touch pwned); x", r.stdout)
        self.assertFalse((self.t / "pwned").exists())

    def test_record_keeps_only_success_without_secrets(self):
        r = self.sa("record", "b", input="echo hi > f\nfalse\necho token=abc123\nmkdir d\ncd d\ntouch g\ndone\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        text = self.sa("show", "b").stdout
        self.assertNotIn("false", text)
        self.assertNotIn("abc123", text)
        import shutil
        shutil.rmtree(self.t / "d")
        self.assertEqual(self.sa("run", "b", "--yes").returncode, 0)
        self.assertTrue((self.t / "d/g").exists())

    def test_names_and_import(self):
        self.assertEqual(self.sa("show", "../x").returncode, 2)
        (self.t / "bad.json").write_text('[{"argv": 1}]')
        self.assertEqual(self.sa("import", "c", "bad.json").returncode, 2)
        self.sa("add", "a", "--", "true")
        self.assertEqual(self.sa("export", "a", "out.json").returncode, 0)
        self.assertEqual(self.sa("import", "c", "out.json").returncode, 0)


if __name__ == "__main__":
    unittest.main()
