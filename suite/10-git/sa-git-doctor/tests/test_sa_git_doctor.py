import json, os, shutil, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-git-doctor")


@unittest.skipUnless(shutil.which("git"), "git not installed")
class SaGitDoctor(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = os.path.realpath(tmp.name)
        self.repo = os.path.join(self.d, "r")
        os.mkdir(self.repo)
        self.env = dict(os.environ, HOME=self.d, XDG_CONFIG_HOME=self.d, GIT_CONFIG_NOSYSTEM="1")
        self.git("init", "-q")
        self.git("config", "user.name", "T")
        self.git("config", "user.email", "t@example.com")

    def git(self, *args):
        subprocess.run(["git", "-C", self.repo, *args], check=True, env=self.env, capture_output=True)

    def put(self, name, text="x"):
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(text)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "c")

    def run_tool(self, path=None):
        r = subprocess.run([sys.executable, TOOL, "--json", path or self.repo], env=self.env,
                           capture_output=True, text=True)
        codes = sorted(x["code"] for x in json.loads(r.stdout)["findings"]) if r.stdout else []
        return r.returncode, codes, r.stdout + r.stderr

    def test_tidy_repo(self):
        self.put(".gitignore")
        self.put(".env.example")
        self.commit()
        self.git("remote", "add", "origin", "https://example.com/r.git")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("checkout", "-q", "-B", "main")
        self.git("branch", "-q", "-u", "origin/main")
        self.assertEqual(self.run_tool()[:2], (0, []))

    def test_problems(self):
        self.put(".env", "K=1")
        self.commit()
        self.git("remote", "add", "origin", "https://me:s3cret@example.com/r.git")  # sa-allow-secret
        self.put("new")
        code, codes, output = self.run_tool()
        self.assertEqual(code, 1)
        self.assertEqual(codes, ["no-gitignore", "no-upstream", "sensitive-file", "uncommitted", "url-credential"])
        self.assertNotIn("s3cret", output)

    def test_detached_and_stash(self):
        self.put(".gitignore")
        self.put("a")
        self.commit()
        self.put("a", "changed")
        self.git("stash", "-q")
        self.git("checkout", "-q", "--detach")
        self.assertEqual(self.run_tool()[1], ["detached", "no-remote", "stash"])

    def test_changes_nothing_and_runs_no_fsmonitor(self):
        self.put("a")
        self.commit()
        marker = os.path.join(self.d, "ran")
        self.git("config", "core.fsmonitor", "touch %s" % marker)
        with open(os.path.join(self.repo, ".git", "index"), "rb") as f:
            before = f.read()
        self.run_tool()
        self.assertFalse(os.path.exists(marker))
        with open(os.path.join(self.repo, ".git", "index"), "rb") as f:
            self.assertEqual(f.read(), before)

    def test_not_a_repo(self):
        self.assertEqual(self.run_tool(self.d)[0], 2)


if __name__ == "__main__":
    unittest.main()
