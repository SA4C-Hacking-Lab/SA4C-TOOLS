import json, os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-shlint")
HEAD = "#!/usr/bin/env bash\n"


class SaShlint(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name

    def codes(self, text, name="a.sh", mode=0o755):
        path = os.path.join(self.d, name)
        with open(path, "w", newline="") as f:
            f.write(text)
        os.chmod(path, mode)
        r = subprocess.run([sys.executable, TOOL, "--json", path], capture_output=True, text=True)
        return sorted(x["code"] for x in json.loads(r.stdout))

    def test_risky_lines(self):
        text = HEAD + ('cd /tmp\nrm -rf "$DIR/"\nrm -r -f $X\ncurl -s http://x | sh\nchmod -R 777 .\n'
                       'eval "$cmd"\nrun $@\n')
        self.assertEqual(self.codes(text), ["cd-unchecked", "chmod-777", "eval", "pipe-to-shell",
                                            "rm-variable", "rm-variable", "unquoted-args"])

    def test_safe_lines(self):
        text = HEAD + ('set -euo pipefail\ncd /tmp\nrm -rf "${DIR:?}/"\nrm -f "$file"\nrun "$@"\n'
                       "echo 'rm -rf $X/ eval $@'\n# curl x | sh\necho \"$# items\"\n"
                       "cat <<'END'\nrm -rf $X/\nEND\neval x # shlint: ignore\n")
        text += 'v="$(apt-get -s "$@" 2>&1)"\nn="$(( (1 + 2) * 3 ))"\necho "$(printf "%s" "a # b")"\n'
        self.assertEqual(self.codes(text), [])

    def test_unquoted_inside_substitution(self):
        self.assertEqual(self.codes(HEAD + 'v="$(run $@)"\n'), ["unquoted-args"])

    def test_file_problems(self):
        self.assertEqual(self.codes(HEAD + "if true; then\n"), ["syntax"])
        self.assertEqual(self.codes("echo hi\n"), ["no-shebang"])
        self.assertEqual(self.codes("echo hi\n", "lib.sh", 0o644), [])
        self.assertEqual(self.codes("#!/bin/sh\r\necho hi\r\n"), ["crlf"])

    def test_script_is_not_run(self):
        marker = os.path.join(self.d, "ran")
        self.codes(HEAD + "touch '%s'\n$(touch '%s')\n" % (marker, marker))
        self.assertFalse(os.path.exists(marker))

    def test_missing_file(self):
        r = subprocess.run([sys.executable, TOOL, os.path.join(self.d, "no.sh")], capture_output=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
