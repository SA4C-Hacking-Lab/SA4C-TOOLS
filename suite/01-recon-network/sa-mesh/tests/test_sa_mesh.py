import os, re, socket, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-mesh")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=60, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


class Mesh(Base):
    def serve(self, data):
        f = self.t / "data.bin"
        f.write_bytes(data)
        p = subprocess.Popen([sys.executable, TOOL, "send", str(f), "--port", "0", "--bind", "127.0.0.1", "--timeout", "30"],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(lambda: (p.kill(), p.communicate()))
        code = p.stdout.readline().split()[-1]
        port = p.stdout.readline().split()[-1]
        return p, code, port

    def recv(self, code, port, d="in"):
        return run("recv", "127.0.0.1", code, "--port", port, "--dir", str(self.t / d))

    def test_transfer_and_no_overwrite(self):
        data = os.urandom(3_000_000)
        (self.t / "in").mkdir()
        (self.t / "in/data.bin").write_text("old")
        p, code, port = self.serve(data)
        r = self.recv(code.lower(), port)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.t / "in/data-1.bin").read_bytes(), data)
        self.assertEqual((self.t / "in/data.bin").read_text(), "old")
        self.assertEqual(p.wait(10), 0)

    def test_wrong_code(self):
        p, code, port = self.serve(b"x")
        bad_token = code[:-1] + ("A" if code[-1] != "A" else "B")
        self.assertEqual(self.recv(bad_token, port).returncode, 2)
        bad_fp = ("A" if code[0] != "A" else "B") + code[1:]
        self.assertIn("মেলে না", self.recv(bad_fp, port).stderr)
        self.assertEqual(list((self.t / "in").glob("*")) if (self.t / "in").exists() else [], [])
        self.assertEqual(self.recv(code, port).returncode, 0)

    def test_bad_input(self):
        self.assertEqual(run("recv", "127.0.0.1", "short").returncode, 2)
        self.assertEqual(run("send", str(self.t)).returncode, 2)


if __name__ == "__main__":
    unittest.main()
