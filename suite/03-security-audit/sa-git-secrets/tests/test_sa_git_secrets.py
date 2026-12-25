import json, os, shutil, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-git-secrets")
# Fake values, joined here so this file does not look like it holds secrets.
AWS = "AKIA" + "ABCDEFGHIJKLMNOP"
GITHUB = "ghp_" + "a1" * 18
KEY = "-----BEGIN " + "PRIVATE KEY-----"


@unittest.skipUnless(shutil.which("git"), "git not installed")
class SaGitSecrets(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = os.path.realpath(tmp.name)
        self.env = dict(os.environ, HOME=self.d, XDG_CONFIG_HOME=self.d, GIT_CONFIG_NOSYSTEM="1",
                        GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@x", GIT_COMMITTER_NAME="T",
                        GIT_COMMITTER_EMAIL="t@x")
        self.git("init", "-q")

    def git(self, *args, check=True):
        return subprocess.run(["git", "-C", self.d, *args], check=check, env=self.env, capture_output=True)

    def put(self, name, text, stage=True):
        with open(os.path.join(self.d, name), "w", encoding="utf-8") as f:
            f.write(text)
        if stage:
            self.git("add", "--", name)

    def run_tool(self, *args):
        return subprocess.run([sys.executable, TOOL, *args, self.d], env=self.env, capture_output=True, text=True)

    def found(self, *args):
        r = self.run_tool("--json", *args)
        return [(x["file"], x["line"], x["code"]) for x in json.loads(r.stdout)]

    def test_staged_findings_are_masked(self):
        self.put("নতুন *.py", "ok\nk = '%s'\nt = '%s'\n%s\n" % (AWS, GITHUB, KEY))
        r = self.run_tool()
        self.assertEqual(r.returncode, 1)
        self.assertNotIn(AWS, r.stdout)
        self.assertNotIn(GITHUB, r.stdout)
        self.assertEqual([x[1:] for x in self.found()],
                         [(2, "aws-access-key"), (3, "github-token"), (4, "private-key")])

    def test_key_header_written_by_code(self):
        self.put("k.kt", 'out.writeText("%s\\n$body")\n' % KEY)
        self.assertEqual(self.found(), [])

    def test_passwords_and_placeholders(self):
        self.put("c", 'password = "hunter2hunter2"\nurl = "postgres://u:realpass@host/db"\n'  # sa-allow-secret
                      'password = "changeme123"\napi_key: "${API_KEY}"\nsecret = "xxxxxxxxxx"\n'
                      'password = "abcdefgh1" # sa-allow-secret\n')
        self.assertEqual([x[1] for x in self.found()], [1, 2])

    def test_only_new_lines_unless_all(self):
        self.put("a", AWS + "\n")
        self.git("commit", "-q", "-m", "c")
        self.put("a", AWS + "\nmore\n")
        self.assertEqual(self.found(), [])
        self.assertEqual(self.found("--all"), [("a", 1, "aws-access-key")])

    def test_unstaged_ignored_and_secret_file(self):
        self.put("u", AWS, stage=False)
        self.assertEqual(self.run_tool().returncode, 0)
        self.put(".env", "")
        self.assertEqual(self.found(), [(".env", 0, "secret-file")])

    def test_hook_script(self):
        """Runs the hook file itself; whether git calls it is not tested here."""
        self.assertEqual(self.run_tool("--install-hook").returncode, 0)
        hook = os.path.join(self.d, ".git", "hooks", "pre-commit")
        self.assertTrue(os.access(hook, os.X_OK))
        self.put("a", AWS)
        self.assertEqual(subprocess.run([hook], cwd=self.d, env=self.env, capture_output=True).returncode, 1)
        self.put("a", "clean")
        self.assertEqual(subprocess.run([hook], cwd=self.d, env=self.env, capture_output=True).returncode, 0)
        self.assertEqual(self.run_tool("--install-hook").returncode, 2)


if __name__ == "__main__":
    unittest.main()
