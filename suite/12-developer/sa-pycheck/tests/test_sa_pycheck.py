import json, os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-pycheck")


class SaPycheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name

    def put(self, name, text):
        path = os.path.join(self.d, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def codes(self, *args):
        r = subprocess.run([sys.executable, TOOL, "--json", *args, self.d], capture_output=True, text=True)
        return r.returncode, sorted(x["code"] for x in json.loads(r.stdout))

    def test_finds_problems(self):
        self.put("a.py", "import os\ndef f(x=[]):\n    try:\n        eval(x)\n    except:\n        pass\n"
                         "    assert (x == None, 'm')\n    return {'a': 1, 'a': 2}\n")
        self.assertEqual(self.codes(), (1, ["assert-tuple", "bare-except", "duplicate-key", "eval",
                                            "mutable-default", "none-compare", "unused-import"]))

    def test_no_false_alarms(self):
        self.put("a.py", "from __future__ import annotations\nimport os.path\nfrom typing import List\n"
                         "from x import y\n__all__ = ['y']\ndef f(a: 'List[int]'):\n    return os.path.join(a)\n")
        self.put("__init__.py", "from a import f\n")
        self.assertEqual(self.codes(), (0, []))

    def test_syntax_and_noqa(self):
        self.put("bad.py", "def f(:\n")
        self.put("q.py", "import os  # noqa\n")
        self.assertEqual(self.codes(), (1, ["syntax"]))

    def test_code_is_not_run(self):
        marker = os.path.join(self.d, "ran")
        self.put("a.py", "open(%r, 'w')\n" % marker)
        self.codes()
        self.assertFalse(os.path.exists(marker))

    def test_scripts_and_skipped_folders(self):
        self.put("tool", "#!/usr/bin/env python3\nimport os\n")
        self.put("venv/x.py", "(\n")
        self.put("notes", "not python (\n")
        self.assertEqual(self.codes(), (1, ["unused-import"]))
        self.assertEqual(self.codes("--syntax-only"), (0, []))

    def test_missing_file(self):
        r = subprocess.run([sys.executable, TOOL, os.path.join(self.d, "no.py")], capture_output=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
