import gzip, io, json, lzma, os, shutil, struct, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-firmware")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=120, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


def cpio(files):
    out = b""
    for name, data in [*files, ("TRAILER!!!", b"")]:
        fields = [0] * 13
        fields[6], fields[11] = len(data), len(name) + 1
        head = b"070701" + b"".join(b"%08x" % x for x in fields) + name.encode() + b"\0"
        out += head + b"\0" * (-len(head) % 4) + data + b"\0" * (-len(data) % 4)
    return out


SHADOW = b"root:$1$abcdefgh$0123456789abcdefghij:19000:0:::\n"


class Firmware(Base):
    def scan(self, data):
        (self.t / "fw.bin").write_bytes(data)
        return run(str(self.t / "fw.bin"))

    def test_nested(self):
        inner = cpio([("etc/shadow", SHADOW), ("etc/init.d/rcS", b"#!/bin/sh\ntelnetd -l /bin/sh\n"),
                      ("lib/x", b"OpenSSL 1.0.2k ")])
        r = self.scan(os.urandom(500) + gzip.compress(inner) + os.urandom(200))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for want in ("পাসওয়ার্ড হ্যাশ", "telnet", "OpenSSL 1.0.2k", "etc/shadow"):
            self.assertIn(want, r.stdout)
        self.assertNotIn("0123456789abcdefghij", r.stdout)

    def test_clean_and_missing(self):
        self.assertEqual(self.scan(b"hello world " * 100).returncode, 0)
        self.assertEqual(run(str(self.t / "no")).returncode, 2)

    def squash(self, tool):
        root = self.t / "root"
        root.mkdir()
        (self.t / "host").write_bytes(SHADOW)
        (root / "link").symlink_to(self.t / "host")
        (root / "key").write_bytes(b"BusyBox v1.36.1 ")
        subprocess.run(["mksquashfs", str(root), str(self.t / "s")], check=True, capture_output=True)
        bin_dir = self.t / "bin"  # offer only the extractor under test
        bin_dir.mkdir()
        (bin_dir / tool).symlink_to(shutil.which(tool))
        (self.t / "fw.bin").write_bytes((self.t / "s").read_bytes())
        r = run(str(self.t / "fw.bin"), env={**os.environ, "PATH": str(bin_dir)})
        self.assertIn("BusyBox v1.36.1", r.stdout, r.stderr)
        self.assertEqual(r.returncode, 0, r.stdout)  # the link was not followed

    @unittest.skipUnless(shutil.which("mksquashfs") and shutil.which("unsquashfs"), "no squashfs-tools")
    def test_unsquashfs(self):
        self.squash("unsquashfs")

    @unittest.skipUnless(shutil.which("mksquashfs") and shutil.which("rdsquashfs"), "no squashfs-tools-ng")
    def test_rdsquashfs(self):
        self.squash("rdsquashfs")


if __name__ == "__main__":
    unittest.main()
