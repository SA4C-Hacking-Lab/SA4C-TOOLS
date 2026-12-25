import json, os, subprocess, sys, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-yaml")


class SaYaml(unittest.TestCase):
    def run_tool(self, command, text):
        r = subprocess.run([sys.executable, "-B", TOOL, command, "-"], input=text.encode(), capture_output=True,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=20)
        return r.returncode, r.stdout.decode()

    def value(self, text):
        code, out = self.run_tool("to-json", text)
        self.assertEqual(code, 0)
        return json.loads(out)

    def test_ambiguous_stay_text(self):
        self.assertEqual(self.value("on: yes\np: 22:22\nd: 2026-12-16\n"),
                         {"on": "yes", "p": "22:22", "d": "2026-12-16"})
        self.assertEqual(self.value("[010, 0x10, true, 1e3]"), [10, 16, True, 1000.0])

    def test_round_trip(self):
        data = {"a": ["on", "010", "0o7", "1e5", "null", "", "22:22", "বাংলা"], "b": [1, 2.5, 1e20, True, None]}
        code, yml = self.run_tool("from-json", json.dumps(data))
        self.assertEqual(code, 0)
        self.assertEqual(self.value(yml), data)
        self.assertEqual(self.value(self.run_tool("fmt", yml)[1]), data)

    def test_merge_and_multi_document(self):
        self.assertEqual(self.value("a: &x {k: 1}\nb: {<<: *x, z: 2}\n")["b"], {"k": 1, "z": 2})
        self.assertEqual(self.value("---\na: 1\n---\nb: 2\n"), [{"a": 1}, {"b": 2}])

    def test_invalid(self):
        for text in ("a: [", "a: 1\na: 2\n", "!!python/object/apply:os.system ['id']", "&a [*a]"):
            self.assertEqual(self.run_tool("check", text)[0], 1, text)

    def test_alias_bombs(self):
        bomb = "a0: &a0 [x,x]\n" + "".join("a%d: &a%d [*a%d,*a%d]\n" % (i, i, i - 1, i - 1) for i in range(1, 40))
        merge = "a0: &a0 {k: 1}\n" + "".join("a%d: &a%d {<<: [*a%d,*a%d]}\n" % (i, i, i - 1, i - 1) for i in range(1, 40))
        for text in (bomb, merge):
            self.assertEqual(self.run_tool("check", text)[0], 1)


if __name__ == "__main__":
    unittest.main()
