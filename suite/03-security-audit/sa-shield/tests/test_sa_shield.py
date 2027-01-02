import gzip, io, json, lzma, os, shutil, struct, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-shield")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=120, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


class Shield(Base):
    def sa(self, props):
        (self.t / "props").write_text("".join(f"[{k}]: [{v}]\n" for k, v in props.items()))
        env = {"HOME": str(self.t), "PATH": str(self.t), "SA_SHIELD_PROPS": str(self.t / "props"),
               "SA_SHIELD_SU_PATHS": str(self.t / "su")}
        r = run("--json", env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout), r.stdout

    def test_good_and_bad(self):
        good = {"ro.build.version.security_patch": "2999-01-01", "ro.boot.verifiedbootstate": "green",
                "ro.crypto.state": "encrypted", "ro.build.tags": "release-keys"}
        d, _ = self.sa(good)
        self.assertEqual((d["score"], d["coverage"]), (100, 100))
        (self.t / "su").touch()
        secret = "ghp_" + "a" * 36
        (self.t / ".bash_history").write_text("git clone " + secret)
        d, raw = self.sa({**good, "ro.build.version.security_patch": "2020-01-01", "service.adb.tcp.port": "5555"})
        self.assertLess(d["score"], 60)
        self.assertNotIn(secret, raw)

    def test_unknown_is_not_counted_as_good(self):
        d, _ = self.sa({})
        self.assertLess(d["coverage"], 50)
        self.assertTrue(all(c["ok"] is None for c in d["checks"][:6]))


if __name__ == "__main__":
    unittest.main()
