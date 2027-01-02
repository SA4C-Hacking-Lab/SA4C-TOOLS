import json, os, select, subprocess, sys, tempfile, time, unittest, zipfile
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-evidence")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=120, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


class Evidence(Base):
    def sa(self, *a):
        return run(*a, env={**os.environ, "SA_EVIDENCE_HOME": str(self.t / "e")})

    def setUp(self):
        super().setUp()
        (self.t / "a.log").write_text("attack")
        self.sa("new", "c1")
        r = self.sa("add", "c1", str(self.t / "a.log"), "--note", "server log")
        self.head = r.stdout.split("head:")[1].split()[0]
        self.case = self.t / "e/c1"

    def test_ok_and_export(self):
        self.assertEqual(self.sa("verify", "c1", "--head", self.head).returncode, 0)
        self.assertEqual(self.sa("export", "c1", str(self.t / "x.zip")).returncode, 0)
        self.assertIn("files/0002-a.log", zipfile.ZipFile(self.t / "x.zip").namelist())
        self.assertEqual(self.sa("export", "c1", str(self.t / "x.zip")).returncode, 2)

    def test_tamper(self):
        f = self.case / "files/0002-a.log"
        f.chmod(0o600)
        f.write_text("changed")
        self.assertEqual(self.sa("verify", "c1").returncode, 1)
        f.write_text("attack")
        ledger = self.case / "ledger.jsonl"
        ledger.write_text(ledger.read_text().replace("server log", "nothing"))
        self.assertEqual(self.sa("verify", "c1").returncode, 1)

    def test_truncation_needs_head(self):
        ledger = self.case / "ledger.jsonl"
        ledger.write_text(ledger.read_text().splitlines()[0] + "\n")
        (self.case / "files/0002-a.log").unlink()
        self.assertEqual(self.sa("verify", "c1").returncode, 0)
        self.assertEqual(self.sa("verify", "c1", "--head", self.head).returncode, 1)


if __name__ == "__main__":
    unittest.main()
