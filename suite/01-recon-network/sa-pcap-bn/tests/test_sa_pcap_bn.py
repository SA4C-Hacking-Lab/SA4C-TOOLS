import gzip, io, json, lzma, os, shutil, struct, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-pcap-bn")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=120, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


def ip(proto, seg, src=(10, 0, 0, 2), dst=(10, 0, 0, 9)):
    return struct.pack(">BBHHHBBH4s4s", 0x45, 0, 20 + len(seg), 0, 0, 64, proto, 0, bytes(src), bytes(dst)) + seg


def tcp(dport, data=b"", flags=0x18):
    return ip(6, struct.pack(">HHIIBBHHH", 40000, dport, 0, 0, 0x50, flags, 0, 0, 0) + data)


def hello(name):
    ext = struct.pack(">HHHBH", 0, len(name) + 5, len(name) + 3, 0, len(name)) + name
    body = b"\3\3" + b"r" * 32 + b"\0" + b"\0\2\x13\x01" + b"\1\0" + struct.pack(">H", len(ext)) + ext
    hs = b"\1" + len(body).to_bytes(3, "big") + body
    return b"\x16\3\1" + struct.pack(">H", len(hs)) + hs


def capture(frames):
    return struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 101) + b"".join(
        struct.pack("<IIII", 0, 0, len(x), len(x)) + x for x in frames)


def ng(frames):
    def block(kind, body):
        body += b"\0" * (-len(body) % 4)
        return struct.pack("<II", kind, len(body) + 12) + body + struct.pack("<I", len(body) + 12)
    out = block(0x0A0D0D0A, struct.pack("<IHHq", 0x1A2B3C4D, 1, 0, -1)) + block(1, struct.pack("<HHI", 101, 0, 0))
    return out + b"".join(block(6, struct.pack("<IIIII", 0, 0, 0, len(x), len(x)) + x) for x in frames)


class Pcap(Base):
    def frames(self):
        q = b"\0\1\1\0\0\1\0\0\0\0\0\0\4demo\4test\0\0\1\0\1"
        dns = ip(17, struct.pack(">HHHH", 5000, 53, 8 + len(q), 0) + q)
        return [dns, tcp(443, hello(b"secure.test")), tcp(80, b"GET / HTTP/1.1\r\nHost: plain.test\r\n"
                b"Authorization: Basic c2VjcmV0\r\n\r\n"), tcp(21, b"PASS hunter2\r\n")] + \
            [tcp(p, flags=2) for p in range(1000, 1025)] + [b"\x45junk"]

    def test_both_formats(self):
        for data in (capture(self.frames()), ng(self.frames())):
            (self.t / "c").write_bytes(data)
            r = run(str(self.t / "c"))
            self.assertEqual(r.returncode, 0, r.stderr)
            for want in ("demo.test", "secure.test", "plain.test", "HTTP Basic", "FTP পাসওয়ার্ড", "port scan"):
                self.assertIn(want, r.stdout)
            self.assertNotIn("hunter2", r.stdout)
            self.assertNotIn("c2VjcmV0", r.stdout)

    def test_not_a_capture(self):
        (self.t / "c").write_text("nope")
        self.assertEqual(run(str(self.t / "c")).returncode, 2)


if __name__ == "__main__":
    unittest.main()
