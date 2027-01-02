import hashlib, json, os, struct, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-codemap")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=60, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()

    def write(self, name, text):
        f = self.t / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
        return f


class Map(Base):
    def sa(self, *a):
        r = run("-C", str(self.t), *a)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_python_impact(self):
        self.write("pkg/__init__.py", "")
        self.write("pkg/core.py", "def engine():\n    pass\n")
        self.write("pkg/mid.py", "from .core import engine\n")
        self.write("app.py", "import pkg.mid\n")
        out = self.sa("impact", "core.py")
        self.assertIn("ধাপ 1: pkg/mid.py", out)
        self.assertIn("ধাপ 2: app.py", out)
        self.assertIn("pkg/core.py:1", self.sa("find", "engine"))

    def test_kotlin_and_js(self):
        self.write("a/Repo.kt", "package x.data\nclass Repo\n")
        self.write("a/Same.kt", "package x.data\nfun load() = Repo()\n")
        self.write("b/Screen.kt", "package x.ui\nimport x.data.Repo\nclass Screen\n")
        self.write("web/util.ts", "export const f = 1\n")
        self.write("web/main.ts", "import { f } from './util'\n")
        g = json.loads(self.sa("graph", "--json"))
        self.assertEqual(g["a/Same.kt"], ["a/Repo.kt"])
        self.assertEqual(g["b/Screen.kt"], ["a/Repo.kt"])
        self.assertEqual(g["web/main.ts"], ["web/util.ts"])
        self.assertIn("graph LR", self.sa("graph"))


if __name__ == "__main__":
    unittest.main()
