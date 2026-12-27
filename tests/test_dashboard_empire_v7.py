import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.approval_system import approval_system
from brain.dashboard_extras import api_empire_overview, api_perms, api_perms_action, api_tools_catalog
from brain.web_dashboard import _Handler


class DashboardEmpireV7Tests(unittest.TestCase):
    def setUp(self):
        self._orig_auto = approval_system.autonomous_mode

    def tearDown(self):
        approval_system.enable_autonomous_mode(self._orig_auto)

    def test_html_contains_empire_hub_and_v7_controls(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}/"
            with urllib.request.urlopen(url, timeout=5) as resp:
                html = resp.read().decode("utf-8")
            self.assertIn('id="pg-empire"', html)
            self.assertIn('data-p="pg-empire"', html)
            self.assertIn('id="kpi-auto"', html)
            self.assertIn('id="emp-tool-list"', html)
            self.assertIn('id="liveStreamBtn"', html)
            self.assertIn("permAction('autonomous',{on:true})", html)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_empire_overview_and_tools_catalog_http(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            with urllib.request.urlopen(base + "/api/empire-overview", timeout=5) as resp:
                overview = json.loads(resp.read())
            self.assertTrue(overview["ok"])
            self.assertIn("autonomous", overview)
            self.assertIn("llm_providers", overview)

            with urllib.request.urlopen(
                base + "/api/tools-catalog?q=software_company&limit=10", timeout=90
            ) as resp:
                catalog = json.loads(resp.read())
            self.assertTrue(catalog["ok"])
            self.assertGreater(catalog["total"], 500)
            names = [t["name"] for t in catalog["tools"]]
            self.assertIn("software_company", names)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_autonomous_toggle_in_perms_api(self):
        res_off = api_perms_action("autonomous", {"on": False})
        self.assertTrue(res_off["ok"])
        self.assertFalse(res_off["autonomous"])
        self.assertFalse(api_perms()["autonomous"])

        res_on = api_perms_action("autonomous", {"on": True})
        self.assertTrue(res_on["ok"])
        self.assertTrue(res_on["autonomous"])
        self.assertTrue(api_perms()["autonomous"])


if __name__ == "__main__":
    unittest.main()
