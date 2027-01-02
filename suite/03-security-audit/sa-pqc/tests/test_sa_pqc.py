import os, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-pqc")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


class Pqc(Base):
    def test_real_keys_and_code(self):
        for alg, extra, name in [("RSA", ["-pkeyopt", "rsa_keygen_bits:2048"], "RSA"), ("ED25519", [], "Ed25519")]:
            subprocess.run(["openssl", "genpkey", "-algorithm", alg, *extra, "-out", str(self.t / (alg + ".pem"))], check=True, capture_output=True)
            r = run(str(self.t / (alg + ".pem")))
            self.assertEqual(r.returncode, 1)
            self.assertIn(name, r.stdout)
        (self.t / "a.py").write_text("x = 1\njwt.encode(p, k, algorithm='ES256')\n")
        self.assertIn("a.py:2  ECC", run(str(self.t)).stdout)

    def test_clean_and_missing(self):
        (self.t / "a.txt").write_text("AES-256-GCM and ML-KEM\n")
        self.assertEqual(run(str(self.t)).returncode, 0)
        self.assertEqual(run("/no/such").returncode, 2)


if __name__ == "__main__":
    unittest.main()
