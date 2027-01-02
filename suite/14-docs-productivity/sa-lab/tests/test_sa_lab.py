import os, re, socket, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-lab")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=60, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


import base64, hashlib, stat


class Lab(Base):
    def sa(self, *a):
        return run(*a, env={**os.environ, "SA_LAB_HOME": str(self.t)})

    def read(self, n, name):
        r = self.sa("start", str(n))
        self.assertEqual(r.returncode, 0, r.stderr)
        return (self.t / "work" / f"{n:02d}" / name).read_bytes()

    def test_every_lab_is_solvable(self):
        ans = {1: base64.b64decode(base64.b64decode(self.read(1, "note.txt"))).decode()}
        log = self.read(2, "auth.log").decode()
        ok = re.findall(r"Accepted password for root from (\S+)", log)
        ans[2] = ok[0]
        salt, digest = re.findall(r"=(\w+)", self.read(3, "hash.txt").decode())
        ans[3] = next(f"{i:04d}" for i in range(10000) if hashlib.sha256(f"{salt}{i:04d}".encode()).hexdigest() == digest)
        raw = bytes.fromhex(self.read(4, "secret.hex").decode())
        ans[4] = next(t for k in range(256) for t in [bytes(c ^ k for c in raw)] if t.startswith(b"SA{")).decode()
        ans[5] = re.search(r"(\d)\. https://bank\.example\.account", self.read(5, "urls.txt").decode())[1]
        self.assertEqual(self.sa("login", "admin", "x").returncode, 1)
        ans[6] = self.sa("login", "admin' --", "x").stdout.split()[-1]
        self.sa("start", "7")
        ans[7] = next(p.name for p in (self.t / "work/07/files").iterdir() if p.stat().st_mode & stat.S_IWOTH)
        ans[8] = re.search(rb"SA\{\w+\}", self.read(8, "app.bin"))[0].decode()
        for n, a in ans.items():
            self.assertEqual(self.sa("check", str(n), a).returncode, 0, n)
        self.assertIn("8/8", self.sa("list").stdout)

    def test_bad_input(self):
        self.assertEqual(self.sa("start", "99").returncode, 2)
        self.assertEqual(self.sa("check", "1", "no").returncode, 1)
        self.assertEqual(self.sa("check", "1").returncode, 2)


if __name__ == "__main__":
    unittest.main()
