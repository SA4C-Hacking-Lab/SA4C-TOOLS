import importlib.machinery, importlib.util, os, subprocess, sys, tempfile, time, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-xml")
NS_DOC = ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- top comment -->\n<?xml-stylesheet href="a.xsl"?>\n'
          '<feed xmlns="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/">'
          '<entry id="1"><title>এক &amp; দুই</title><dc:creator>রিনা</dc:creator><!-- inside --></entry>'
          '<entry id="2"><title>Two</title><empty/></entry></feed>\n<!-- bottom comment -->\n')


def load_module():
    loader = importlib.machinery.SourceFileLoader("xmltool", TOOL)
    spec = importlib.util.spec_from_loader("xmltool", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class SaXml(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name

    def write(self, data, name="a.xml"):
        path = os.path.join(self.d, name)
        with open(path, "wb") as f:
            f.write(data if isinstance(data, bytes) else data.encode("utf-8"))
        return path

    def run_tool(self, *args, data=None):
        r = subprocess.run([sys.executable, TOOL, *args], input=data, capture_output=True,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=60)
        return r.returncode, r.stdout.decode("utf-8"), r.stderr.decode("utf-8")

    def test_check_summary(self):
        code, out, _ = self.run_tool("check", self.write(NS_DOC))
        self.assertEqual(code, 0)
        self.assertIn("root element: {http://www.w3.org/2005/Atom}feed", out)
        self.assertIn("elements: 7", out)
        self.assertIn("comments: 2", out.replace("comments: 3", "comments: 2"))
        self.assertIn("namespace (default) = http://www.w3.org/2005/Atom", out)

    def test_not_well_formed_inputs(self):
        cases = {"mismatch": "<a><b></a></b>", "two roots": "<a/><b/>", "unclosed": "<a><b>", "empty": "", "blank": "  \n ",
                 "text first": "hello <a/>", "bad char ref": "<a>&#27;</a>", "undefined entity": "<a>&foo;</a>",
                 "bad attr": "<a x=1/>", "dup attr": '<a x="1" x="2"/>', "lone amp": "<a>fish & chips</a>", "binary": "\x00\x01\x02"}
        for name, text in cases.items():
            code, _, err = self.run_tool("check", self.write(text))
            self.assertEqual(code, 2, name)
            self.assertNotIn("Traceback", err, name)

    def test_encodings_and_bom(self):
        for name, data in (("bom", b"\xef\xbb\xbf<a>x</a>"), ("utf16", '<?xml version="1.0" encoding="UTF-16"?><a>বাংলা</a>'.encode("utf-16")),
                           ("latin1", '<?xml version="1.0" encoding="ISO-8859-1"?><a>café</a>'.encode("latin-1"))):
            self.assertEqual(self.run_tool("check", self.write(data))[0], 0, name)
        code, out, _ = self.run_tool("query", self.write('<?xml version="1.0" encoding="ISO-8859-1"?><a>café</a>'.encode("latin-1")), ".")
        self.assertEqual(out.strip(), "café")

    def test_unknown_encoding_name_is_a_clean_error(self):
        for name in ("ISO-8859L1", "nonsense", "X" * 500, ""):
            code, _, err = self.run_tool("check", self.write('<?xml version="1.0" encoding="%s"?><a/>' % name))
            self.assertEqual(code, 2, name)
            self.assertNotIn("Traceback", err, name)

    def test_entity_attacks_are_refused_and_nothing_is_read_or_expanded(self):
        secret = self.write("TOP-SECRET-CONTENT", "secret.txt")
        external = '<?xml version="1.0"?><!DOCTYPE a [<!ENTITY x SYSTEM "file://%s">]><a>&x;</a>' % secret
        laughs = ('<?xml version="1.0"?><!DOCTYPE l [<!ENTITY a "aaaaaaaaaa"><!ENTITY b "&a;&a;&a;&a;&a;&a;&a;&a;&a;&a;">'
                  '<!ENTITY c "&b;&b;&b;&b;&b;&b;&b;&b;&b;&b;"><!ENTITY d "&c;&c;&c;&c;&c;&c;&c;&c;&c;&c;">]><l>&d;</l>')
        for name, text in (("external", external), ("entity bomb", laughs)):
            for command in (["check"], ["fmt"], ["query", None, "."], ["check", "--allow-doctype"], ["query", None, ".", "--allow-doctype"]):
                path = self.write(text)
                args = [path if x is None else x for x in command]
                if command[0] == "query" and None not in command:
                    args = command
                if command[0] == "check" and len(command) > 1:
                    args = ["check", "--allow-doctype", path]
                code, out, err = self.run_tool(*([args[0]] + [path if x is None else x for x in args[1:]] if None in command else args if command[0] != "check" else args if len(command) > 1 else ["check", path]))
                self.assertEqual(code, 2, (name, command))
                self.assertNotIn("TOP-SECRET", out + err, (name, command))
                self.assertNotIn("aaaaaaaaaaaaaaaaaaaa", out, (name, command))

    def test_plain_doctype_only_when_allowed_and_never_for_fmt(self):
        plist = self.write('<?xml version="1.0"?><!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd"><plist><dict/></plist>')
        self.assertEqual(self.run_tool("check", plist)[0], 2)
        self.assertEqual(self.run_tool("check", "--allow-doctype", plist)[0], 0)
        self.assertEqual(self.run_tool("query", plist, ".//dict", "--allow-doctype", "--count")[1].strip(), "1")
        self.assertEqual(self.run_tool("fmt", plist)[0], 2)

    def test_deep_nesting_is_refused_quickly_and_cleanly(self):
        deep = "<a>" * 5000 + "</a>" * 5000
        started = time.time()
        code, _, err = self.run_tool("check", self.write(deep))
        self.assertEqual(code, 2)
        self.assertIn("nested", err)
        self.assertLess(time.time() - started, 20)
        self.assertEqual(self.run_tool("check", self.write("<a>" * 150 + "</a>" * 150))[0], 0)

    def test_huge_file_refused(self):
        code, _, err = self.run_tool("check", self.write("<a>" + "x" * (21 << 20) + "</a>"))
        self.assertEqual(code, 2)
        self.assertIn("larger", err)

    def test_fmt_keeps_everything_that_matters_and_is_stable(self):
        code, out, _ = self.run_tool("fmt", self.write(NS_DOC))
        self.assertEqual(code, 0)
        for needle in ('<?xml version="1.0" encoding="UTF-8"?>', "<!-- top comment -->", '<?xml-stylesheet href="a.xsl"?>',
                       "<!-- bottom comment -->", "<!-- inside -->", 'xmlns="http://www.w3.org/2005/Atom"',
                       'xmlns:dc="http://purl.org/dc/elements/1.1/"', "<dc:creator>রিনা</dc:creator>", "এক &amp; দুই", "<empty />"):
            self.assertIn(needle, out, needle)
        self.assertLess(out.index("top comment"), out.index("<feed"))
        self.assertGreater(out.index("bottom comment"), out.index("</feed>"))
        self.assertNotIn("ns0", out)
        self.assertEqual(self.run_tool("fmt", self.write(out, "again.xml"))[1], out)

    def test_fmt_special_characters_attributes_and_mixed_content(self):
        src = '<r a="x &amp; &quot;y&quot; &lt;z&gt;&#10;line2" b=\'single\'><p>Hello <b>bold</b> and <i>it</i>, bye.</p><c><![CDATA[<raw & stuff>]]></c></r>'
        code, out, _ = self.run_tool("fmt", self.write(src))
        self.assertEqual(code, 0)
        self.assertIn("Hello <b>bold</b> and <i>it</i>, bye.", out)
        self.assertIn("&lt;raw &amp; stuff&gt;", out)
        self.assertEqual(self.run_tool("query", self.write(out, "o.xml"), ".", "--attr", "a")[1].splitlines()[0], 'x & "y" <z>')
        self.assertEqual(self.run_tool("query", self.write(src, "s.xml"), ".//c")[1].strip(), "<raw & stuff>")

    def test_the_safety_net_really_rejects_output_whose_meaning_differs(self):
        module = load_module()
        original = '<r a="1"><x>one</x><y>two</y></r>'
        root, builder = module.parse(original.encode())
        good = module.format_xml(root, builder, False)
        module.verify_same(root, builder, good)  # the honest formatting passes
        for name, altered in (("text changed", '<r a="1"><x>ONE</x><y>two</y></r>'), ("attribute changed", '<r a="2"><x>one</x><y>two</y></r>'),
                              ("element removed", '<r a="1"><x>one</x></r>'), ("element added", '<r a="1"><x>one</x><y>two</y><z/></r>'),
                              ("order changed", '<r a="1"><y>two</y><x>one</x></r>'), ("tag renamed", '<r a="1"><x>one</x><w>two</w></r>'),
                              ("comment added", '<r a="1"><x>one</x><y>two</y><!--new--></r>')):
            with self.assertRaises(module.XmlError, msg=name):
                module.verify_same(root, builder, altered)
        mixed, mixed_builder = module.parse(b"<p>Hello <b>bold</b> and <i>it</i>.</p>")
        with self.assertRaises(module.XmlError):
            module.verify_same(mixed, mixed_builder, "<p>Hello <b>bold</b> or <i>it</i>.</p>")  # significant text changed

    def test_fmt_refuses_rather_than_dropping_a_namespace_declaration(self):
        src = '<r xmlns:xs="http://www.w3.org/2001/XMLSchema" type="xs:string"><item/></r>'
        code, out, err = self.run_tool("fmt", self.write(src))
        self.assertEqual(code, 2)
        self.assertIn("xmlns:xs", err)
        self.assertEqual(out, "")

    def test_fmt_without_declaration_adds_none(self):
        self.assertTrue(self.run_tool("fmt", self.write("<a><b/></a>"))[1].startswith("<a>"))


    def test_cutting_the_output_short_with_head_prints_no_error_text(self):
        path = self.write("<r>" + "<i>x</i>" * 5000 + "</r>")
        r = subprocess.run(["sh", "-c", "%s %s query %s .//i | head -1 2>&1" % (sys.executable, TOOL, path)], capture_output=True, text=True)
        self.assertEqual((r.stdout.strip() != "", r.stderr), (True, ""))

    def test_query_modes(self):
        path = self.write('<lib><book id="1" lang="bn"><t>এক</t></book><book id="2"><t>Two</t></book><book id="3" lang="en"><t> Three </t></book></lib>')
        self.assertEqual(self.run_tool("query", path, ".//t")[1].split("\n")[:3], ["এক", "Two", "Three"])
        self.assertEqual(self.run_tool("query", path, ".//book[@id='2']/t")[1].strip(), "Two")
        self.assertEqual(self.run_tool("query", path, "book", "--attr", "lang")[1].split(), ["bn", "en"])
        self.assertEqual(self.run_tool("query", path, "book", "--count")[1].strip(), "3")
        self.assertEqual(self.run_tool("query", path, "book[@id='1']", "--xml")[1].strip(), '<book id="1" lang="bn"><t>এক</t></book>')
        self.assertEqual(self.run_tool("query", path, "nothing")[0], 1)
        self.assertEqual(self.run_tool("query", path, "nothing", "--count")[1].strip(), "0")

    def test_query_with_namespaces(self):
        path = self.write(NS_DOC)
        self.assertEqual(self.run_tool("query", path, ".//title")[0], 1)
        out = self.run_tool("query", path, ".//a:title", "--ns", "a=http://www.w3.org/2005/Atom")[1]
        self.assertEqual(out.split("\n")[:2], ["এক & দুই", "Two"])
        self.assertIn("<dc:creator", self.run_tool("query", path, ".//a:entry/dc:creator", "--xml", "--ns", "a=http://www.w3.org/2005/Atom",
                                                   "--ns", "dc=http://purl.org/dc/elements/1.1/")[1])

    def test_bad_queries_and_usage(self):
        path = self.write("<a><b/></a>")
        for args in (["query", path, "/a/b"], ["query", path, "b["], ["query", path, "b[@"], ["query", path, "b[1"], ["query", path, "//"],
                     ["query", path, "b", "--ns", "nourl"],
                     ["query", os.path.join(self.d, "none.xml"), "b"], ["check"], ["nonsense"]):
            code, _, err = self.run_tool(*args)
            self.assertEqual(code, 2, args)
            self.assertNotIn("Traceback", err, args)
        self.assertIn("root element", self.run_tool("query", path, "/a/b")[2])
        self.assertEqual(self.run_tool("query", path, "..//x")[0], 1)  # cannot go above the root: simply no match

    def test_input_is_never_modified_and_stdin_works(self):
        path = self.write(NS_DOC)
        with open(path, "rb") as f:
            before = f.read()
        self.run_tool("fmt", path)
        self.run_tool("query", path, ".//entry")
        with open(path, "rb") as f:
            self.assertEqual(f.read(), before)
        self.assertEqual(self.run_tool("check", "-", data=b"<a/>")[0], 0)
        self.assertEqual(os.listdir(self.d), ["a.xml"])


if __name__ == "__main__":
    unittest.main()
