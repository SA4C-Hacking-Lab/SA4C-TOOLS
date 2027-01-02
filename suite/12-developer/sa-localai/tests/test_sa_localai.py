import hashlib, json, os, struct, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-localai")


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


def gguf(name, ctx=4096):
    def s(x):
        return struct.pack("<Q", len(x)) + x.encode()
    kv = [("general.architecture", 8, s("llama")), ("general.name", 8, s(name)),
          ("tokenizer.tokens", 9, struct.pack("<IQ", 8, 2) + s("a") + s("b")),
          ("llama.context_length", 4, struct.pack("<I", ctx)), ("llama.block_count", 4, struct.pack("<I", 2)),
          ("llama.embedding_length", 4, struct.pack("<I", 64)), ("llama.attention.head_count", 4, struct.pack("<I", 4))]
    return b"GGUF" + struct.pack("<IQQ", 3, 0, len(kv)) + b"".join(s(k) + struct.pack("<I", t) + v for k, t, v in kv)


class AI(Base):
    def sa(self, *a, free_mb=4000):
        self.write("meminfo", f"MemTotal: 8000000 kB\nMemAvailable: {free_mb * 1024} kB\n")
        env = {**os.environ, "SA_LOCALAI_MEMINFO": str(self.t / "meminfo"), "SA_LOCALAI_MODELS": str(self.t / "m"),
               "PATH": f"{self.t}:{os.environ['PATH']}"}
        return run(*a, env=env)

    def setUp(self):
        super().setUp()
        (self.t / "m").mkdir()
        (self.t / "m/small.gguf").write_bytes(gguf("small"))
        with open(self.t / "m/big.gguf", "wb") as f:
            f.write(gguf("big"))
            f.truncate(2 << 30)  # sparse
        self.write("llama-cli", f"#!{sys.executable}\nimport sys\nprint(' '.join(sys.argv[1:]))\n").chmod(0o755)

    def test_picks_what_fits(self):
        self.assertIn("big.gguf -c 2048 -n 5", self.sa("run", "--", "-n", "5").stdout)
        self.assertIn("small.gguf", self.sa("run", free_mb=1000).stdout)
        self.assertEqual(self.sa("run", str(self.t / "m/big.gguf"), free_mb=1000).returncode, 2)
        self.assertIn("✘ big", self.sa("list", free_mb=1000).stdout)

    def test_bad_files_and_get(self):
        self.write("m/bad.gguf", "junk")
        r = self.sa("list")
        self.assertEqual(r.returncode, 0)
        self.assertIn("bad.gguf", r.stderr)
        self.assertEqual(self.sa("get", "http://x/y.gguf", "--sha256", "0" * 64).returncode, 2)


if __name__ == "__main__":
    unittest.main()
