import os, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-verify")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


class Verify(Base):
    def test_hash(self):
        f = self.t / "f"
        f.write_text("abc")
        good = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        self.assertEqual(run("hash", str(f), good).returncode, 0)
        self.assertEqual(run("hash", str(f), "0" * 64).returncode, 2)
        self.assertEqual(run("hash", str(f), "xx").returncode, 3)

    def test_deb_signed_chain(self):
        import hashlib
        g = self.t / "gnupg"
        g.mkdir(mode=0o700)
        gpg = ["gpg", "--homedir", str(g), "--batch", "--pinentry-mode", "loopback", "--passphrase", ""]
        sh = lambda *a: subprocess.run(a, check=True, capture_output=True)
        sh(*gpg, "--quick-generate-key", "t@example.com", "ed25519", "sign", "never")
        key = self.t / "key.asc"
        key.write_bytes(subprocess.run([*gpg, "--armor", "--export"], check=True, capture_output=True).stdout)
        root = self.t / "p"
        (root / "DEBIAN").mkdir(parents=True)
        (root / "DEBIAN").chmod(0o755)  # dpkg-deb rejects 0700, the default under umask 077
        (root / "DEBIAN/control").write_text("Package: x\nVersion: 1\nArchitecture: all\nMaintainer: a\nDescription: d\n")
        deb = self.t / "x.deb"
        sh("dpkg-deb", "-Zxz", "-b", str(root), str(deb))
        lists = self.t / "lists"
        lists.mkdir()
        sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
        index = lists / "host_dists_s_main_binary-all_Packages"
        index.write_text("Package: x\nVersion: 1\nArchitecture: all\nSHA256: %s\n\n" % sha(deb))
        rel = self.t / "Release"
        rel.write_text("Suite: s\nSHA256:\n %s %d main/binary-all/Packages\n" % (sha(index), index.stat().st_size))
        sh(*gpg, "--clearsign", "-o", str(lists / "host_dists_s_InRelease"), str(rel))
        args = ("deb", str(deb), "--lists", str(lists), "--key", str(key))
        r = run(*args)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        index.write_text(index.read_text() + "Package: evil\n")  # index no longer matches the signature
        self.assertEqual(run(*args).returncode, 1)
        deb.write_bytes(deb.read_bytes() + b"x\n")
        self.assertIn(run(*args).returncode, (2, 3))
        sums = self.t / "SUMS"
        sums.write_text("%s  x.deb\n" % sha(deb))
        sh(*gpg, "--detach-sign", "-o", str(self.t / "SUMS.sig"), str(sums))
        a = ("sums", str(sums), "--sig", str(self.t / "SUMS.sig"), "--key", str(key))
        self.assertEqual(run(*a).returncode, 0)
        sums.write_text(sums.read_text() + "\n")
        self.assertEqual(run(*a).returncode, 2)
        sh("gpgconf", "--homedir", str(g), "--kill", "all")


if __name__ == "__main__":
    unittest.main()
