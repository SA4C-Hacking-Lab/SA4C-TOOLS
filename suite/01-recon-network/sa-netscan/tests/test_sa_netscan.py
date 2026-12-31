import importlib.machinery
import importlib.util
import os
import sys
import unittest

SRC = os.path.join(os.path.dirname(__file__), "..", "src", "sa-netscan")
loader = importlib.machinery.SourceFileLoader("sa_netscan", SRC)
spec = importlib.util.spec_from_loader("sa_netscan", loader)
mod = importlib.util.module_from_spec(spec)
sys.modules["sa_netscan"] = mod
loader.exec_module(mod)


class VendorLookup(unittest.TestCase):
    def test_known_prefix(self):
        self.assertEqual(mod.vendor_for("D8:3A:DD:11:22:33"), "TP-Link")

    def test_unknown_prefix(self):
        self.assertEqual(mod.vendor_for("00:11:22:33:44:55"), "Unknown")

    def test_no_mac(self):
        self.assertEqual(mod.vendor_for(None), "Unknown")

    def test_case_and_dashes(self):
        self.assertEqual(mod.vendor_for("d8-3a-dd-aa-bb-cc"), "TP-Link")


class PortSeverity(unittest.TestCase):
    def test_telnet_is_critical(self):
        self.assertEqual(mod.port_severity(23, False), "critical")

    def test_tr069_is_critical_even_on_host(self):
        self.assertEqual(mod.port_severity(7547, False), "critical")

    def test_smb_is_high(self):
        self.assertEqual(mod.port_severity(445, False), "high")

    def test_https_is_low(self):
        self.assertEqual(mod.port_severity(443, False), "low")

    def test_unknown_port_is_info(self):
        self.assertEqual(mod.port_severity(9999, False), "info")

    def test_router_ssh_stricter_than_host_ssh(self):
        self.assertEqual(mod.port_severity(22, True), "medium")
        self.assertEqual(mod.port_severity(22, False), "low")


class DeviceSeverity(unittest.TestCase):
    def test_worst_wins(self):
        ports = {80: "", 23: "", 443: ""}
        self.assertEqual(mod.device_severity(ports, False), "critical")

    def test_no_ports_is_info(self):
        self.assertEqual(mod.device_severity({}, False), "info")


class PortParsing(unittest.TestCase):
    def test_single_and_range(self):
        self.assertEqual(mod.parse_ports("22,80,8000-8002"), [22, 80, 8000, 8001, 8002])

    def test_dedupe_and_sort(self):
        self.assertEqual(mod.parse_ports("80,22,22"), [22, 80])


class PaintHelper(unittest.TestCase):
    def test_disabled_returns_plain(self):
        self.assertEqual(mod.paint("x", "critical", False), "x")

    def test_enabled_wraps_in_ansi(self):
        out = mod.paint("x", "critical", True)
        self.assertTrue(out.startswith("\033["))
        self.assertTrue(out.endswith("\033[0m"))

    def test_unknown_kind_returns_plain(self):
        self.assertEqual(mod.paint("x", "nope", True), "x")


if __name__ == "__main__":
    unittest.main()
