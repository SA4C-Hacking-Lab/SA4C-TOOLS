import importlib.machinery
import importlib.util
import os
import sys
import unittest

SRC = os.path.join(os.path.dirname(__file__), "..", "src", "sa-osint")
loader = importlib.machinery.SourceFileLoader("sa_osint", SRC)
spec = importlib.util.spec_from_loader("sa_osint", loader)
mod = importlib.util.module_from_spec(spec)
sys.modules["sa_osint"] = mod
loader.exec_module(mod)


class SpfSeverity(unittest.TestCase):
    def test_missing_is_medium(self):
        sev, _ = mod.spf_severity(None)
        self.assertEqual(sev, "medium")

    def test_plus_all_is_critical(self):
        sev, _ = mod.spf_severity("v=spf1 +all")
        self.assertEqual(sev, "critical")

    def test_soft_fail_is_medium(self):
        sev, _ = mod.spf_severity("v=spf1 ~all")
        self.assertEqual(sev, "medium")

    def test_hard_fail_is_low(self):
        sev, _ = mod.spf_severity("v=spf1 -all")
        self.assertEqual(sev, "low")


class DmarcSeverity(unittest.TestCase):
    def test_missing_is_high(self):
        sev, _ = mod.dmarc_severity(None)
        self.assertEqual(sev, "high")

    def test_reject_is_low(self):
        sev, _ = mod.dmarc_severity("v=DMARC1; p=reject")
        self.assertEqual(sev, "low")

    def test_quarantine_is_medium(self):
        sev, _ = mod.dmarc_severity("v=DMARC1; p=quarantine")
        self.assertEqual(sev, "medium")

    def test_none_policy_is_high(self):
        sev, _ = mod.dmarc_severity("v=DMARC1; p=none")
        self.assertEqual(sev, "high")


class BreachProvidersSkip(unittest.TestCase):
    def test_hibp_skips_without_key(self):
        status, names, note = mod.check_hibp("a@b.com", None, 1)
        self.assertEqual(status, "skipped")
        self.assertIsNone(names)
        self.assertIn("no API key", note)

    def test_leakcheck_skips_without_key(self):
        status, names, note = mod.check_leakcheck("a@b.com", None, 1)
        self.assertEqual(status, "skipped")

    def test_dehashed_skips_without_key_or_user(self):
        status, names, note = mod.check_dehashed("a@b.com", None, None, 1)
        self.assertEqual(status, "skipped")
        status, names, note = mod.check_dehashed("a@b.com", "key", None, 1)
        self.assertEqual(status, "skipped")

    def test_intelx_skips_without_key(self):
        status, names, note = mod.check_intelx("a@b.com", None, 1)
        self.assertEqual(status, "skipped")


class NodeTree(unittest.TestCase):
    def test_unique_evidence_ids(self):
        n1 = mod.Node("A", "x")
        n2 = mod.Node("B", "y")
        self.assertNotEqual(n1.ev, n2.ev)

    def test_add_returns_child_and_links_it(self):
        root = mod.Node("ROOT", "r")
        child = root.add("K", "v", "note", "low")
        self.assertIn(child, root.children)
        self.assertEqual(child.kind, "K")

    def test_to_dict_includes_children(self):
        root = mod.Node("ROOT", "r")
        root.add("K", "v")
        d = root.to_dict()
        self.assertEqual(len(d["children"]), 1)


class PaintHelper(unittest.TestCase):
    def test_disabled_returns_plain(self):
        self.assertEqual(mod.paint("x", "critical", False), "x")

    def test_enabled_wraps(self):
        self.assertTrue(mod.paint("x", "low", True).startswith("\033["))


if __name__ == "__main__":
    unittest.main()
