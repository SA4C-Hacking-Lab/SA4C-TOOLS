import hashlib, json, os, struct, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-selftest")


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


class Self(Base):
    def tool(self, name, code):
        self.write(f"s/cat/{name}/tool.json", json.dumps({"name": name, "depends": ["python"]}))
        self.write(f"s/cat/{name}/src/{name}", "#!/usr/bin/env python3\n" + code)

    def test_reports_broken(self):
        self.tool("sa-good", "")
        self.tool("sa-bad", "raise SystemExit('boom')")
        r = run("--suite", str(self.t / "s"), "--report", str(self.t / "r.txt"))
        self.assertEqual(r.returncode, 1, r.stdout)
        report = (self.t / "r.txt").read_text()
        self.assertIn("✔ sa-good", report)
        self.assertIn("✘ sa-bad", report)
        self.assertIn("boom", report)

    def test_empty_suite(self):
        self.assertEqual(run("--suite", str(self.t)).returncode, 2)


if __name__ == "__main__":
    unittest.main()
