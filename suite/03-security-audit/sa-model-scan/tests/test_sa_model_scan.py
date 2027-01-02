import os, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-model-scan")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


import collections, io, json, pickle, struct, zipfile


class Evil:
    def __reduce__(self):
        return (os.system, ("touch PWNED",))


class Model(Base):
    def scan(self, name, data):
        (self.t / name).write_bytes(data)
        return run(str(self.t / name), cwd=self.t).returncode

    def test_evil_pickle_every_protocol_never_runs(self):
        for proto in range(6):
            self.assertEqual(self.scan("e.pkl", pickle.dumps(Evil(), proto)), 2, proto)
        self.assertEqual(self.scan("two.pt", pickle.dumps(1, 4) + pickle.dumps(Evil(), 4)), 2)
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("m/data.pkl", pickle.dumps(Evil(), 2))
        self.assertEqual(self.scan("m.pt", buf.getvalue()), 2)
        self.assertFalse((self.t / "PWNED").exists())

    def test_memoized_names(self):
        data = b"\x80\x04\x8c\x02os\x94\x8c\x06system\x940h\x00h\x01\x93."
        self.assertEqual(self.scan("m.pkl", data), 2)

    def test_plain_and_broken(self):
        self.assertEqual(self.scan("ok.pkl", pickle.dumps({"w": [1.0], "o": collections.OrderedDict()}, 4)), 0)
        self.assertEqual(self.scan("bad.pkl", b"\x80\x04\x95"), 3)
        self.assertEqual(self.scan("x.onnx", b"abc"), 3)
        self.assertEqual(self.scan("empty.pkl", b""), 3)

    def test_safetensors(self):
        head = json.dumps({"a": {"dtype": "U8", "shape": [2], "data_offsets": [0, 2]}}).encode()
        good = struct.pack("<Q", len(head)) + head + b"ab"
        self.assertEqual(self.scan("m.safetensors", good), 0)
        self.assertEqual(self.scan("m.safetensors", struct.pack("<Q", 10**12) + head), 2)

    def test_gguf_template(self):
        s = lambda x: struct.pack("<Q", len(x)) + x
        base = b"GGUF" + struct.pack("<IQQ", 3, 0, 1) + s(b"tokenizer.chat_template") + struct.pack("<I", 8)
        self.assertEqual(self.scan("a.gguf", base + s(b"{{ m }}")), 0)
        self.assertEqual(self.scan("a.gguf", base + s(b"{{ x.__class__ }}")), 2)
        self.assertEqual(self.scan("a.gguf", base), 3)


if __name__ == "__main__":
    unittest.main()
