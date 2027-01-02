import json, os, select, subprocess, sys, tempfile, time, unittest, zipfile
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-pqlock")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=120, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


try:
    from cryptography.hazmat.primitives.asymmetric import mlkem
    mlkem.MLKEM768PrivateKey.generate()
    HAS = True
except Exception:
    HAS = False


@unittest.skipUnless(HAS, "no ML-KEM in python-cryptography")
class Lock(Base):
    def sa(self, *a, pw="long-passphrase"):
        return run(*a, env={**os.environ, "SA_PQLOCK_PASSPHRASE": pw}, cwd=self.t)

    def setUp(self):
        super().setUp()
        self.assertEqual(self.sa("keygen", "me").returncode, 0)

    def test_roundtrip_sizes(self):
        for n in (0, 1, 65536, 200000):
            data = os.urandom(n)
            (self.t / f"f{n}").write_bytes(data)
            self.assertEqual(self.sa("encrypt", f"f{n}", "--to", "me.pub").returncode, 0)
            r = self.sa("decrypt", f"f{n}.sapq", "--key", "me.key", "--out", f"o{n}")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual((self.t / f"o{n}").read_bytes(), data)

    def test_tamper_truncate_wrong_key(self):
        (self.t / "f").write_bytes(os.urandom(140000))
        self.sa("encrypt", "f", "--to", "me.pub")
        good = (self.t / "f.sapq").read_bytes()
        flipped = good[:-1] + bytes([good[-1] ^ 1])
        cut = good[:6 + 32 + 1088 + 2 * (65536 + 16)]  # ends exactly on a chunk boundary
        for bad in (flipped, cut):
            (self.t / "b.sapq").write_bytes(bad)
            self.assertEqual(self.sa("decrypt", "b.sapq", "--key", "me.key").returncode, 2)
            self.assertFalse((self.t / "b").exists())
        self.sa("keygen", "other")
        self.assertEqual(self.sa("decrypt", "f.sapq", "--key", "other.key", "--out", "z").returncode, 2)
        self.assertEqual(self.sa("decrypt", "f.sapq", "--key", "me.key", "--out", "z", pw="wrong-pass").returncode, 2)
        self.assertEqual(self.sa("decrypt", "f.sapq", "--key", "me.key").returncode, 2)  # f already exists
        self.assertEqual(list(self.t.glob(".sapq-*")), [])


if __name__ == "__main__":
    unittest.main()
