import json, os, signal, subprocess, sys, tempfile, time, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-vault")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=60, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


try:
    import cryptography
    HAS = True
except ImportError:
    HAS = False


@unittest.skipUnless(HAS, "no python-cryptography")
class Vault(Base):
    def sa(self, *a, pw="correct-horse", extra=None, **kw):
        env = {**os.environ, "SA_VAULT_HOME": str(self.t / "v"), "SA_VAULT_PASSPHRASE": pw, **(extra or {})}
        return run(*a, env=env, **kw)

    def test_store_and_inject(self):
        self.assertEqual(self.sa("init").returncode, 0)
        self.assertEqual(self.sa("set", "API_KEY", input="s3cr3t-value\n").returncode, 0)
        self.assertNotIn("s3cr3t", (self.t / "v/vault.json").read_text())
        self.assertEqual(self.sa("get", "API_KEY").stdout, "s3cr3t-value\n")
        r = self.sa("run", "-e", "K=API_KEY", "--", "sh", "-c", 'echo "$K:$SA_VAULT_PASSPHRASE"')
        self.assertEqual(r.stdout, "s3cr3t-value:\n")
        self.assertEqual(self.sa("get", "API_KEY", pw="wrong-pass-1").returncode, 2)
        self.assertEqual(self.sa("init").returncode, 2)
        self.sa("rm", "API_KEY")
        self.assertEqual(self.sa("get", "API_KEY").returncode, 2)

    def test_tamper_and_short_passphrase(self):
        self.assertEqual(self.sa("init", pw="short").returncode, 2)
        self.sa("init")
        f = self.t / "v/vault.json"
        d = json.loads(f.read_text())
        d["box"] = ("A" if d["box"][0] != "A" else "B") + d["box"][1:]
        f.write_text(json.dumps(d))
        self.assertEqual(self.sa("list").returncode, 2)

    def test_keystore_backend_with_fake(self):
        fake = self.t / "termux-keystore"
        fake.write_text(f"#!{sys.executable}\nimport sys,hashlib\n"
                        "if sys.argv[1]=='sign': sys.stdout.buffer.write(hashlib.shake_256(sys.stdin.buffer.read()).digest(256))\n")
        fake.chmod(0o755)
        path = {"PATH": f"{self.t}:{os.environ['PATH']}"}
        self.assertEqual(self.sa("init", "--keystore", extra=path).returncode, 0)
        self.sa("set", "X", input="1", extra=path)
        self.assertEqual(self.sa("get", "X", extra=path).stdout, "1\n")


if __name__ == "__main__":
    unittest.main()
