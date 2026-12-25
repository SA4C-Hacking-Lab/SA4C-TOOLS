import json, os, shutil, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-pkg-why")
# One fake program, installed under the names of the three real tools.
FAKE = r'''#!%s
import os, sys
DEPENDS = {"app": ["libfoo", "libshared"], "libfoo": ["libbar"], "tool": ["libshared"], "viewer": ["libimg"],
           "alt": ["libimg"]}
ALT = {("viewer", "libimg"), ("alt", "libimg")}
INSTALLED = {"app", "libfoo", "libbar", "tool", "libshared", "libold", "libimg", "viewer", "alt", "base"}
MANUAL = {"app", "tool", "viewer"}
name = os.path.basename(sys.argv[0]); args = sys.argv[1:]
if name == "apt-mark":
    print("\n".join(sorted(MANUAL)))
elif name == "dpkg-query":
    pkg = args[-1]
    if pkg not in INSTALLED:
        sys.exit(1)
    print("install ok installed\t1.0\t" + ("yes" if pkg == "base" else ""))
elif name == "apt-cache":
    assert "--" in args
    for pkg in args[args.index("--") + 1:]:
        print(pkg); print("Reverse Depends:")
        for who, deps in sorted(DEPENDS.items()):
            if pkg in deps and who in INSTALLED:
                print((" |" if (who, pkg) in ALT else "  ") + who)
'''


class SaPkgWhy(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name
        for tool in ("apt-cache", "apt-mark", "dpkg-query"):
            path = os.path.join(self.d, tool)
            with open(path, "w") as f:
                f.write(FAKE % sys.executable)
            os.chmod(path, 0o755)

    def run_tool(self, *args, bindir=None):
        r = subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True,
                           env=dict(os.environ, SA_PKG_BIN=bindir or self.d))
        return r.returncode, r.stdout, r.stderr

    def info(self, package):
        code, out, err = self.run_tool("--json", package)
        self.assertEqual(code, 0, err)
        return json.loads(out)

    def test_chain_to_manual_package(self):
        r = self.info("libbar")
        self.assertFalse(r["manual"])
        self.assertEqual([c["path"] for c in r["chains"]], [["app", "libfoo", "libbar"]])
        self.assertEqual([d["name"] for d in r["dependents"]], ["libfoo"])

    def test_manual_and_also_needed(self):
        r = self.info("libshared")
        self.assertEqual(sorted(c["manual"] for c in r["chains"]), ["app", "tool"])
        text = self.run_tool("app")[1]
        self.assertIn("asked for it", text)
        self.assertIn("tool -> libshared", self.run_tool("libshared")[1])

    def test_unneeded_and_essential(self):
        self.assertIn("autoremove", self.run_tool("libold")[1])
        self.assertTrue(self.info("base")["essential"])

    def test_alternatives_are_flagged(self):
        r = self.info("libimg")
        self.assertTrue(all(c["maybe"] for c in r["chains"]))
        self.assertIn("alternatives", self.run_tool("libimg")[1])

    def test_not_installed_and_bad_input(self):
        self.assertEqual(self.run_tool("nothing")[0], 1)
        self.assertEqual(self.run_tool("--bad name")[0], 2)
        self.assertEqual(self.run_tool("../x")[0], 2)
        self.assertEqual(self.run_tool("app\n")[0], 2)

    def test_missing_tools(self):
        code, _, err = self.run_tool("app", bindir=os.path.join(self.d, "empty"))
        self.assertEqual(code, 2)
        self.assertIn("not found", err)

    @unittest.skipUnless(shutil.which("apt-cache") and shutil.which("dpkg-query"), "needs real apt")
    def test_real_system_smoke(self):
        env = {k: v for k, v in os.environ.items() if k != "SA_PKG_BIN"}
        r = subprocess.run([sys.executable, TOOL, "--json", "dpkg"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["package"], "dpkg")


if __name__ == "__main__":
    unittest.main()
