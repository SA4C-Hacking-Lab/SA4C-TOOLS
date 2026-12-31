import importlib.util, io, json, os, socket, struct, sys, tempfile, unittest
from importlib.machinery import SourceFileLoader
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL_PATH = os.path.join(HERE, "..", "src", "sa-osint")

loader = SourceFileLoader("sa_osint", TOOL_PATH)
spec = importlib.util.spec_from_loader("sa_osint", loader)
sa_osint = importlib.util.module_from_spec(spec)
loader.exec_module(sa_osint)


def run_main(args, capsys_out=True):
    buf = io.StringIO()
    old = sys.stdout
    try:
        if capsys_out:
            sys.stdout = buf
        try:
            rc = sa_osint.main(args)
        except SystemExit as e:  # argparse's --version/--help/bad-args exit this way
            rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    finally:
        sys.stdout = old
    return rc, buf.getvalue()


class ArgValidation(unittest.TestCase):
    def test_bad_email(self):
        rc, _ = run_main(["not-an-email"])
        self.assertEqual(rc, 2)

    def test_bad_site(self):
        rc, _ = run_main(["a@b.com", "--sites", "nonsense"])
        self.assertEqual(rc, 2)

    def test_bad_timeout(self):
        rc, _ = run_main(["a@b.com", "--timeout", "0"])
        self.assertEqual(rc, 2)

    def test_version(self):
        rc, out = run_main(["--version"])
        self.assertEqual(rc, 0)
        self.assertIn("sa-osint", out)


class DnsPacketRoundTrip(unittest.TestCase):
    """Builds a fake DNS response by hand and checks the parser reads it back."""

    def _header(self, qid, ancount):
        return struct.pack(">HHHHHH", qid, 0x8180, 1, ancount, 0, 0)

    def test_mx_record(self):
        qid = 1234
        question = sa_osint._encode_name("example.com") + struct.pack(">HH", 15, 1)
        name_ptr = struct.pack(">H", 0xC00C)  # pointer back to the question name
        rdata = struct.pack(">H", 10) + sa_osint._encode_name("mail.example.com")
        answer = name_ptr + struct.pack(">HHIH", 15, 1, 300, len(rdata)) + rdata
        packet = self._header(qid, 1) + question + answer
        fake_sock = mock.Mock()
        fake_sock.recvfrom.return_value = (packet, ("1.1.1.1", 53))
        with mock.patch.object(socket, "socket", return_value=fake_sock), \
             mock.patch.object(sa_osint.random, "randint", return_value=qid):
            result = sa_osint.dns_query("example.com", "MX")
        self.assertEqual(result, ["10 mail.example.com"])

    def test_txt_record_spf(self):
        qid = 55
        question = sa_osint._encode_name("example.com") + struct.pack(">HH", 16, 1)
        txt = b"v=spf1 include:_spf.example.com ~all"
        rdata = bytes([len(txt)]) + txt
        answer = struct.pack(">H", 0xC00C) + struct.pack(">HHIH", 16, 1, 300, len(rdata)) + rdata
        packet = self._header(qid, 1) + question + answer
        fake_sock = mock.Mock()
        fake_sock.recvfrom.return_value = (packet, ("1.1.1.1", 53))
        with mock.patch.object(socket, "socket", return_value=fake_sock), \
             mock.patch.object(sa_osint.random, "randint", return_value=qid):
            result = sa_osint.dns_query("example.com", "TXT")
        self.assertEqual(result, [txt.decode()])

    def test_nxdomain_returns_empty(self):
        qid = 9
        question = sa_osint._encode_name("nope.invalid") + struct.pack(">HH", 1, 1)
        header = struct.pack(">HHHHHH", qid, 0x8183, 1, 0, 0, 0)  # rcode 3
        packet = header + question
        fake_sock = mock.Mock()
        fake_sock.recvfrom.return_value = (packet, ("1.1.1.1", 53))
        with mock.patch.object(socket, "socket", return_value=fake_sock), \
             mock.patch.object(sa_osint.random, "randint", return_value=qid):
            result = sa_osint.dns_query("nope.invalid", "A")
        self.assertEqual(result, [])

    def test_timeout_raises_osinterror(self):
        fake_sock = mock.Mock()
        fake_sock.recvfrom.side_effect = socket.timeout()
        with mock.patch.object(socket, "socket", return_value=fake_sock):
            with self.assertRaises(sa_osint.OsintError):
                sa_osint.dns_query("example.com", "A")


class GravatarCheck(unittest.TestCase):
    def test_found_with_profile(self):
        def fake_fetch(url, method="GET", headers=None, timeout=5.0):
            if "/avatar/" in url:
                return 200, b""
            return 200, json.dumps({"entry": [{"displayName": "seemtobe"}]}).encode()
        with mock.patch.object(sa_osint, "fetch_url", side_effect=fake_fetch):
            node = sa_osint.check_gravatar("john@example.com", 5.0)
        self.assertIsNotNone(node)
        self.assertEqual(node.children[0].label, "DISPLAYS_NAME")
        self.assertEqual(node.children[0].value, "seemtobe")

    def test_not_found(self):
        with mock.patch.object(sa_osint, "fetch_url", return_value=(404, b"")):
            node = sa_osint.check_gravatar("nobody@example.com", 5.0)
        self.assertIsNone(node)

    def test_network_error_is_silent(self):
        with mock.patch.object(sa_osint, "fetch_url", side_effect=sa_osint.OsintError("boom")):
            node = sa_osint.check_gravatar("a@b.com", 5.0)
        self.assertIsNone(node)


class GithubCommitCheck(unittest.TestCase):
    def test_links_username(self):
        body = json.dumps({"items": [{"author": {"login": "jp2222"}}]}).encode()
        with mock.patch.object(sa_osint, "fetch_url", return_value=(200, body)):
            result = sa_osint.check_github_commits("john123@gmail.com", 5.0)
        self.assertIsNotNone(result)
        node, login = result
        self.assertEqual(login, "jp2222")
        self.assertEqual(node.label, "COMMITS_AS")

    def test_no_items_returns_none(self):
        body = json.dumps({"items": []}).encode()
        with mock.patch.object(sa_osint, "fetch_url", return_value=(200, body)):
            self.assertIsNone(sa_osint.check_github_commits("nobody@x.com", 5.0))

    def test_rate_limited_returns_none(self):
        with mock.patch.object(sa_osint, "fetch_url", return_value=(403, b"")):
            self.assertIsNone(sa_osint.check_github_commits("a@b.com", 5.0))


class UsernameReuseCheck(unittest.TestCase):
    def test_found_on_gitlab_and_dockerhub(self):
        def fake_fetch(url, method="GET", headers=None, timeout=5.0):
            if "gitlab" in url or "dockerhub" in url or "hub.docker" in url:
                return 200, b""
            return 404, b""
        with mock.patch.object(sa_osint, "fetch_url", side_effect=fake_fetch):
            nodes = sa_osint.check_username_reuse("jp2222", ["gitlab", "chess", "dockerhub"], 5.0)
        labels_found = {n.value for n in nodes}
        self.assertTrue(any("gitlab" in v for v in labels_found))
        self.assertTrue(any("docker" in v for v in labels_found))
        self.assertFalse(any("chess" in v for v in labels_found))
        for n in nodes:
            self.assertEqual(n.confidence, "possible")

    def test_github_site_is_skipped_as_a_guess(self):
        with mock.patch.object(sa_osint, "fetch_url", return_value=(200, b"")):
            nodes = sa_osint.check_username_reuse("jp2222", ["github"], 5.0)
        self.assertEqual(nodes, [])


class BreachCheck(unittest.TestCase):
    def test_no_key_configured(self):
        node = sa_osint.check_breach("a@b.com", None, 5.0)
        self.assertIn("skipped", node.note)

    def test_found_breaches(self):
        body = json.dumps([{"Name": "ExampleCo", "BreachDate": "2026-12-19"}]).encode()
        with mock.patch.object(sa_osint, "fetch_url", return_value=(200, body)):
            node = sa_osint.check_breach("a@b.com", "k", 5.0)
        self.assertEqual(node.label, "EXPOSED_IN")
        self.assertEqual(node.children[0].value, "ExampleCo")

    def test_clean_record_returns_none(self):
        with mock.patch.object(sa_osint, "fetch_url", return_value=(404, b"")):
            self.assertIsNone(sa_osint.check_breach("a@b.com", "k", 5.0))


class EndToEndScan(unittest.TestCase):
    def test_full_scan_json_and_csv(self):
        def fake_fetch(url, method="GET", headers=None, timeout=5.0):
            if "haveibeenpwned" in url:
                return 404, b""
            if "/avatar/" in url:
                return 404, b""
            if "api.github.com" in url:
                return 200, json.dumps({"items": [{"author": {"login": "jp2222"}}]}).encode()
            if "gitlab.com" in url:
                return 200, b""
            if "docker" in url:
                return 404, b""
            if "chess" in url:
                return 404, b""
            if "ipwho.is" in url:
                return 200, json.dumps({"success": True, "connection": {"asn": 15169, "isp": "Google LLC"}}).encode()
            return 404, b""

        def fake_dns(name, qtype, resolver="1.1.1.1", timeout=3.0):
            if qtype == "MX":
                return ["5 alt1.gmail-smtp-in.l.google.com"]
            if qtype == "TXT" and name.startswith("_dmarc"):
                return ["v=DMARC1; p=none"]
            if qtype == "TXT":
                return ["v=spf1 redirect=_spf.google.com"]
            if qtype == "A":
                return ["142.250.207.165"]
            return []

        with mock.patch.object(sa_osint, "fetch_url", side_effect=fake_fetch), \
             mock.patch.object(sa_osint, "dns_query", side_effect=fake_dns):
            with tempfile.TemporaryDirectory() as tmp:
                out = os.path.join(tmp, "ev.csv")
                rc, text = run_main(["john123@gmail.com", "--json", "--evidence-out", out])
                self.assertEqual(rc, 0)
                data = json.loads(text)
                self.assertEqual(data["email"], "john123@gmail.com")
                labels = {c["label"] for c in data["evidence"]}
                self.assertIn("USES_DOMAIN", labels)
                self.assertIn("COMMITS_AS", labels)
                with open(out) as f:
                    rows = f.read()
                self.assertIn("HAS_USERNAME", rows)
                self.assertIn("jp2222", rows)

    def test_table_output_has_tree_chars(self):
        with mock.patch.object(sa_osint, "fetch_url", return_value=(404, b"")), \
             mock.patch.object(sa_osint, "dns_query", return_value=[]):
            rc, text = run_main(["a@b.com"])
        self.assertEqual(rc, 0)
        self.assertIn("a@b.com", text)
        self.assertIn("USES_DOMAIN", text)


if __name__ == "__main__":
    unittest.main()
