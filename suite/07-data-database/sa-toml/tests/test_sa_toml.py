import importlib.machinery, importlib.util, json, os, random, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-toml")


def load_module():
    loader = importlib.machinery.SourceFileLoader("tomltool", TOOL)
    spec = importlib.util.spec_from_loader("tomltool", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


DOC = '''title = "বাংলা TOML"
ratio = 1.5
big = 9007199254740993
on = true
when = 2026-12-20T10:30:00Z
day = 2026-12-20
[server]
ports = [8000, 8001]
name = "a \\"quoted\\" \\\\ name"
[server.tls]
enabled = false
[[servers]]
host = "one"
[[servers]]
host = "two"
tags = ["x", "y"]
[servers.limits]
max = 5
'''


class SaToml(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name
        self.module = load_module()

    def write(self, data, name="a.toml"):
        path = os.path.join(self.d, name)
        with open(path, "wb") as f:
            f.write(data if isinstance(data, bytes) else data.encode("utf-8"))
        return path

    def run_tool(self, *args, data=None):
        r = subprocess.run([sys.executable, TOOL, *args], input=data, capture_output=True,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=60)
        return r.returncode, r.stdout.decode("utf-8"), r.stderr.decode("utf-8")

    def test_check_and_to_json(self):
        path = self.write(DOC)
        code, out, _ = self.run_tool("check", path)
        self.assertEqual(code, 0)
        self.assertIn("OK: valid TOML", out)
        data = json.loads(self.run_tool("to-json", path)[1])
        self.assertEqual((data["title"], data["when"], data["day"], data["big"]), ("বাংলা TOML", "2026-12-20T10:30:00+00:00", "2026-12-20", 9007199254740993))
        self.assertEqual(data["servers"][1], {"host": "two", "tags": ["x", "y"], "limits": {"max": 5}})
        self.assertEqual(data["server"]["name"], 'a "quoted" \\ name')

    def test_invalid_toml_gives_a_position_and_never_a_traceback(self):
        cases = {"duplicate key": "a = 1\na = 2\n", "bad value": "a = nope\n", "unclosed string": 'a = "x\n', "bad escape": 'a = "\\q"\n',
                 "redefined table": "[t]\nx=1\n[t]\ny=2\n", "no equals": "just text\n", "bad date": "d = 2026-13-45\n",
                 "table over key": "a = 1\n[a]\nb = 2\n", "binary": "\x00\x01", "unclosed array": "a = [1, 2\n", "bad unicode": "a = \"\\uD800\"\n"}
        for name, text in cases.items():
            code, _, err = self.run_tool("check", self.write(text))
            self.assertEqual(code, 1, name)
            self.assertNotIn("Traceback", err, name)
            self.assertIn("sa-toml: ", err)
        self.assertIn("line 2", self.run_tool("check", self.write("a = 1\na = 2\n"))[2])
        self.assertEqual(self.run_tool("check", self.write(b"a = '\xff'\n"))[0], 1)

    def test_nan_and_inf_cannot_go_to_json(self):
        path = self.write("good = 1\nbad = inf\n")
        self.assertEqual(self.run_tool("check", path)[0], 0)
        code, _, err = self.run_tool("to-json", path)
        self.assertEqual(code, 1)
        self.assertIn("root.bad", err)

    def test_json_to_toml_covers_every_shape(self):
        shapes = {
            "nested": {"a": {"b": {"c": 1}}, "z": 2},
            "array of tables": {"items": [{"n": 1}, {"n": 2, "sub": {"x": True}}]},
            "tables inside tables inside arrays": {"a": [{"b": [{"c": 1}, {"c": 2}], "d": {"e": 3}}]},
            "mixed array": {"m": [1, "two", [3], {"k": "v"}, 2.5, False]},
            "nested arrays": {"n": [[1, 2], [3, [4, 5]], []]},
            "empty things": {"e": {}, "l": [], "s": "", "n": {"inner": {}}},
            "odd keys": {"a b": 1, "a.b": 2, "": 3, 'q"uote': 4, "বাংলা": 5, "x-y_z": 6, "1": 7},
            "strings": {"s": 'quote " backslash \\ newline \n tab \t cr \r bell \x07 del \x7f unicode é 日本 😀'},
            "numbers": {"i": -5, "z": 0, "big": 12345678901234567890, "f": 1e300, "tiny": 5e-324, "neg0": -0.0, "pi": 3.141592653589793, "whole": 7.0},
            "bools": {"t": True, "f": False},
        }
        for name, value in shapes.items():
            code, out, err = self.run_tool("from-json", "-", data=json.dumps(value).encode())
            self.assertEqual(code, 0, (name, err))
            self.assertEqual(self.module.load_toml(out.encode("utf-8")), value, name)
            if name == "array of tables":
                self.assertIn("[[items]]", out)  # the readable form, not one long inline line

    def test_round_trip_toml_json_toml(self):
        path = self.write(DOC.replace("when = 2026-12-20T10:30:00Z\nday = 2026-12-20\n", ""))
        as_json = self.run_tool("to-json", path)[1]
        back = self.run_tool("from-json", "-", data=as_json.encode())[1]
        self.assertEqual(self.module.load_toml(back.encode()), self.module.load_toml(open(path, "rb").read()))

    def test_random_structures_always_read_back_identically(self):
        rng = random.Random(5)
        alphabet = ['a', 'b', ' ', '.', '"', "\\", "\n", "é", "日", "-", "_", "1", "\t", "'", "[", "]", "=", "#", "\x1b"]

        def text():
            return "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 6)))

        def value(depth):
            kind = rng.randint(0, 7 if depth < 4 else 3)
            if kind == 0:
                return rng.randint(-10 ** 6, 10 ** 6)
            if kind == 1:
                return rng.choice([0.5, -2.25, 1e22, 3.0, 1e-7])
            if kind == 2:
                return text()
            if kind == 3:
                return rng.random() < 0.5
            if kind in (4, 5):
                return [value(depth + 1) for _ in range(rng.randint(0, 4))]
            return {text(): value(depth + 1) for _ in range(rng.randint(0, 4))}

        for i in range(600):
            doc = {text(): value(0) for _ in range(rng.randint(0, 5))}
            code, out, err = self.run_tool("from-json", "-", data=json.dumps(doc).encode()) if i < 40 else (0, None, "")
            text_out = out if out is not None else self.module.dump_toml(doc)
            self.assertEqual(self.module.load_toml(text_out.encode("utf-8")), doc, (i, doc))

    def test_things_json_can_say_but_toml_cannot_are_refused_clearly(self):
        cases = {"null": '{"a": null}', "null deep": '{"a": {"b": [1, null]}}', "top-level list": "[1, 2]", "top-level number": "5",
                 "duplicate key": '{"a": 1, "a": 2}', "NaN": '{"a": NaN}', "Infinity": '{"a": -Infinity}', "lone surrogate": '{"a": "\\ud800"}',
                 "broken": "{", "empty": "", "binary": "\x00"}
        for name, text in cases.items():
            code, out, err = self.run_tool("from-json", "-", data=text.encode())
            self.assertEqual(code, 1, name)
            self.assertEqual(out, "", name)
            self.assertNotIn("Traceback", err, name)
        self.assertIn("root.a.b[1]", self.run_tool("from-json", "-", data=b'{"a": {"b": [1, null]}}')[2])

    def test_the_writer_cannot_silently_change_data(self):
        """If the writer ever produced something that reads back differently, nothing may be printed."""
        for name, damage in (("a line lost", lambda out: out.pop()), ("a value altered", lambda out: out.__setitem__(0, out[0].replace("1", "2")))):
            original = self.module.emit

            def broken(path, table, out, damage=damage):
                original(path, table, out)
                damage(out)

            self.module.emit = broken
            try:
                with self.assertRaises(self.module.TomlError, msg=name) as ctx:
                    self.module.dump_toml({"a": 1, "b": 2})
            finally:
                self.module.emit = original
            self.assertIn("internal check failed", str(ctx.exception))
        self.assertEqual(self.module.dump_toml({"a": 1, "b": 2}), "a = 1\nb = 2\n")


    def test_cutting_the_output_short_with_head_prints_no_error_text(self):
        path = self.write("\n".join("k%d = %d" % (i, i) for i in range(5000)))
        r = subprocess.run(["sh", "-c", "%s %s to-json %s | head -1 2>&1" % (sys.executable, TOOL, path)], capture_output=True, text=True)
        self.assertEqual((r.stdout.strip() != "", r.stderr), (True, ""))

    def test_get_paths(self):
        path = self.write(DOC + '[a]\n"x.y" = "dotted"\n')
        for query, expected in (("title", "বাংলা TOML"), ("server.ports", "[8000, 8001]"), ("server.ports.1", "8001"), ("server.tls.enabled", "false"),
                                ("servers.1.limits.max", "5"), ("servers.1.tags", '["x", "y"]'), ('a."x.y"', "dotted"), ("day", "2026-12-20"),
                                ("server.name", 'a "quoted" \\ name')):
            code, out, err = self.run_tool("get", path, query)
            self.assertEqual((code, out.strip()), (0, expected), (query, err))
        for missing in ("nope", "server.nope", "servers.5", "server.ports.9", "title.x"):
            code, _, err = self.run_tool("get", path, missing)
            self.assertEqual(code, 1, missing)
            self.assertIn("not found", err, missing)
            self.assertNotIn("Traceback", err, missing)
        self.assertEqual(self.run_tool("get", path, 'a."x.y')[0], 1)

    def test_files_stdin_size_and_python_version(self):
        path = self.write("a = 1\n")
        before = open(path, "rb").read()
        self.run_tool("check", path)
        self.run_tool("to-json", path)
        self.assertEqual(open(path, "rb").read(), before)
        self.assertEqual(self.run_tool("check", "-", data=b"a = 1\n")[0], 0)
        self.assertEqual(self.run_tool("check", os.path.join(self.d, "none.toml"))[0], 2)
        self.assertEqual(self.run_tool("check", self.write(b"a = '" + b"x" * (11 << 20) + b"'"))[0], 1)
        self.assertEqual(self.run_tool("check", self.write(b"\xef\xbb\xbfa = 1\n"))[0], 0)
        saved = self.module.tomllib
        self.module.tomllib = None
        self.addCleanup(lambda: setattr(self.module, "tomllib", saved))
        with self.assertRaises(self.module.TomlError) as ctx:
            self.module.load_toml(b"a = 1")
        self.assertIn("3.11", str(ctx.exception))

    def test_deep_nesting_is_a_clean_error(self):
        deep = "a = " + "[" * 5000 + "]" * 5000 + "\n"
        code, _, err = self.run_tool("check", self.write(deep))
        self.assertEqual(code, 1)
        self.assertNotIn("Traceback", err)
        code, _, err = self.run_tool("from-json", "-", data=("{\"a\": " + "[" * 5000 + "]" * 5000 + "}").encode())
        self.assertEqual(code, 1)
        self.assertNotIn("Traceback", err)


if __name__ == "__main__":
    unittest.main()
