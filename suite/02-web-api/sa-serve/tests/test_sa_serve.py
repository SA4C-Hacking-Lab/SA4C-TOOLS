import http.client, os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-serve")


class SaServe(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = os.path.join(tmp.name, "site")
        self.put("index.html", "home")
        self.put("sub/বাংলা.txt", "ok")
        self.put("sub/<b>.txt", "x")
        self.put(".env", "SECRET")
        self.put("../outside", "PRIVATE")
        os.symlink("../outside", os.path.join(self.root, "leak"))
        os.symlink(".env", os.path.join(self.root, "alias"))
        os.mkdir(os.path.join(self.root, "trap"))
        os.symlink("../../outside", os.path.join(self.root, "trap", "index.html"))
        self.proc = subprocess.Popen([sys.executable, TOOL, self.root, "-p", "0"], text=True,
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.addCleanup(self.stop)
        self.port = int(self.proc.stdout.readline().rstrip().rstrip("/").rsplit(":", 1)[1])

    def stop(self):
        self.proc.terminate()
        self.proc.wait(timeout=10)
        self.proc.stdout.close()

    def put(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def get(self, path, method="GET", host=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        c.request(method, path, headers={"Host": host} if host else {})
        r = c.getresponse()
        body = r.read().decode("utf-8", "replace")
        c.close()
        return r.status, body

    def test_serves_files(self):
        self.assertEqual(self.get("/"), (200, "home"))
        self.assertEqual(self.get("/sub/%E0%A6%AC%E0%A6%BE%E0%A6%82%E0%A6%B2%E0%A6%BE.txt"), (200, "ok"))

    def test_listing_is_escaped(self):
        body = self.get("/sub/")[1]
        self.assertIn("&lt;b&gt;.txt", body)
        self.assertNotIn("<b>", body)

    def test_private_things_blocked(self):
        for path in ("/.env", "/%2eenv", "/leak", "/alias", "/trap/", "/../outside", "/%2e%2e/outside", "/%00"):
            status, body = self.get(path)
            self.assertNotEqual(status, 200, path)
            self.assertNotIn("PRIVATE", body)
            self.assertNotIn("SECRET", body)

    def test_read_only_and_host_check(self):
        self.assertEqual(self.get("/", "POST")[0], 501)
        self.assertEqual(self.get("/", host="evil.example")[0], 403)
        self.assertEqual(self.get("/", host="localhost:%d" % self.port)[0], 200)


if __name__ == "__main__":
    unittest.main()
