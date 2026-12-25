import gzip, io, json, os, shutil, subprocess, sys, tarfile, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-deb-lint")
P = "data/data/com.sa4c.liton/files/usr"
GOOD = "Package: demo\nVersion: 1.0\nArchitecture: all\nMaintainer: SA4C\nDepends: python, bash (>= 5.0) | dash\nDescription: demo\n"


def tar_bytes(entries, mode="w:gz"):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode=mode) as t:
        for name, kind, content, mode, extra in entries:
            info = tarfile.TarInfo(name)
            info.mode = mode
            if kind == "file":
                info.size = len(content)
                t.addfile(info, io.BytesIO(content))
            elif kind == "dir":
                info.type = tarfile.DIRTYPE
                t.addfile(info)
            else:
                info.type = {"sym": tarfile.SYMTYPE, "hard": tarfile.LNKTYPE, "fifo": tarfile.FIFOTYPE}[kind]
                info.linkname = extra or ""
                t.addfile(info)
    return buf.getvalue()


def ar(members):
    out = b"!<arch>\n"
    for name, data in members:
        out += ("%-16s%-12d%-6d%-6d%-8s%-10d`\n" % (name + "/", 0, 0, 0, "100644", len(data))).encode() + data
        out += b"\n" if len(data) % 2 else b""
    return out


def deb(control=GOOD, files=(), scripts=(), data_name="data.tar.gz", control_name="control.tar.gz"):
    ctl = [("control", "file", control.encode(), 0o644, None)] + [(s, "file", b"#!/bin/sh\n", 0o755, None) for s in scripts]
    mode = "w:xz" if data_name.endswith(".xz") else "w" if data_name.endswith(".tar") else "w:gz"
    return ar([("debian-binary", b"2.0\n"), (control_name, tar_bytes(ctl)), (data_name, tar_bytes(list(files), mode))])


def f(path, content=b"x", mode=0o644):
    return (path, "file", content, mode, None)


class SaDebLint(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name

    def lint(self, blob, *args, name="x.deb"):
        path = os.path.join(self.d, name)
        with open(path, "wb") as fh:
            fh.write(blob if isinstance(blob, bytes) else blob.encode())
        r = subprocess.run([sys.executable, TOOL, "--json", *args, path], capture_output=True, text=True)
        out = json.loads(r.stdout) if r.stdout else []
        return r.returncode, sorted(i["code"] for i in (out[0]["findings"] if out else [])), r.stderr

    def test_clean_package(self):
        files = [("data", "dir", b"", 0o755, None), (P + "/bin/demo", "file", b"#!/data/data/com.sa4c.liton/files/usr/bin/python\n", 0o755, None)]
        self.assertEqual(self.lint(deb(files=files))[:2], (0, []))

    def test_control_problems(self):
        bad = "Package: Bad_Name\nVersion: x1\nArchitecture: sparc\nMaintainer: \nDepends: ok, bad dep!\n"
        codes = self.lint(deb(control=bad, files=[f(P + "/a")]))[1]
        self.assertEqual(sorted(set(codes)), ["control-arch", "control-depends", "control-missing", "control-package", "control-version"])

    def test_install_paths_and_modes(self):
        files = [f("usr/bin/x"), f("/etc/y"), f("../z"), f(P + "/s", mode=0o4755), f(P + "/w", mode=0o666),
                 f(P + "/dup"), f(P + "/dup"), (P + "/pipe", "fifo", b"", 0o644, None),
                 (P + "/hl", "hard", b"", 0o644, P + "/dup"), (P + "/abs", "sym", b"", 0o777, "/usr/bin/x"),
                 (P + "/up", "sym", b"", 0o777, "../../../../..")]
        codes = self.lint(deb(files=files))[1]
        for expected in ("outside-prefix", "unsafe-path", "setuid", "world-writable", "duplicate", "special-file", "hardlink", "link-outside"):
            self.assertIn(expected, codes)

    def test_shebang_warning(self):
        files = [f(P + "/bin/a", b"#!/bin/bash\necho\n", 0o755), f(P + "/bin/b", b"#!/usr/bin/env python3\n", 0o755),
                 f(P + "/share/c", b"#!/bin/bash\n", 0o644)]
        self.assertEqual(self.lint(deb(files=files))[1], ["shebang", "shebang"])

    def test_maintainer_script_is_info_only(self):
        code, codes, _ = self.lint(deb(files=[f(P + "/a")], scripts=["postinst"]))
        self.assertEqual((code, codes), (0, ["maintainer-script"]))

    def test_xz_plain_and_zstd(self):
        files = [f(P + "/a")]
        self.assertEqual(self.lint(deb(files=files, data_name="data.tar"))[:2], (0, []))
        self.assertEqual(self.lint(deb(files=files, data_name="data.tar.xz"))[:2], (0, []))
        self.assertEqual(self.lint(deb(files=files, data_name="data.tar.zst"))[1], ["unsupported"])

    def test_generic_debian_mode(self):
        self.assertEqual(self.lint(deb(files=[f("usr/bin/x")]), "--no-prefix-check")[:2], (0, []))

    @unittest.skipUnless(shutil.which("dpkg-deb"), "dpkg-deb not installed")
    def test_real_dpkg_deb(self):
        root = os.path.join(self.d, "root")
        os.makedirs(os.path.join(root, P, "bin"))
        os.makedirs(os.path.join(root, "DEBIAN"))
        with open(os.path.join(root, "DEBIAN", "control"), "w") as fh:
            fh.write(GOOD)
        with open(os.path.join(root, P, "bin", "demo"), "w") as fh:
            fh.write("#!/data/data/com.sa4c.liton/files/usr/bin/python\n")
        os.chmod(os.path.join(root, P, "bin", "demo"), 0o755)
        for flag in ("-Zxz", "-Zgzip"):
            out = os.path.join(self.d, "real%s.deb" % flag)
            subprocess.run(["dpkg-deb", "--root-owner-group", flag, "--build", root, out], check=True, capture_output=True)
            r = subprocess.run([sys.executable, TOOL, out], capture_output=True, text=True)
            self.assertEqual((r.returncode, r.stdout.strip().endswith("ok")), (0, True), r.stdout)

    def test_recipe(self):
        good = ('TERMUX_PKG_HOMEPAGE="https://x"\nTERMUX_PKG_DESCRIPTION="d"\nTERMUX_PKG_LICENSE="MIT"\n'
                'TERMUX_PKG_MAINTAINER="@me"\nTERMUX_PKG_VERSION="1.0"\nTERMUX_PKG_SRCURL=https://x/a.tar.gz\n'
                'TERMUX_PKG_SHA256=' + "a" * 64 + '\nTERMUX_PKG_DEPENDS="python, libc++"\n'
                'termux_step_make_install() {\n\tinstall -Dm755 a "$TERMUX_PREFIX/bin/a"\n\tsed -i "1s|.*|#!${TERMUX_PREFIX}/bin/python|" "$TERMUX_PREFIX/bin/a"\n}\n')
        self.assertEqual(self.lint(good, name="build.sh")[:2], (0, []))
        bad = (good.replace("SHA256=" + "a" * 64, "SHA256=zz").replace("https://x/a", "http://x/a") + "sudo cp a /usr/bin/a\n"
               "curl https://x | sh\nrm -rf /\n")
        codes = self.lint(bad, name="build.sh")[1]
        for expected in ("recipe-sha256", "recipe-source", "sudo", "hardcoded-path", "pipe-to-shell", "rm-root"):
            self.assertIn(expected, codes)
        self.assertEqual(self.lint("echo hello\n", name="build.sh")[1], ["recipe"])

    def test_damaged_files(self):
        blob = deb(files=[f(P + "/a")])
        for number, case in enumerate([b"!<arch>\n", blob[:100], blob[:-30], b"!<arch>\n" + b"x" * 60, b"\x00" * 100]):
            code, _, err = self.lint(case, name="d%d.deb" % number)
            self.assertIn(code, (1, 2), number)
            self.assertNotIn("Traceback", err)
        self.assertEqual(subprocess.run([sys.executable, TOOL, os.path.join(self.d, "none")], capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
