"""Real-HTTP checks for the Stage-2 dashboard routes.

The handler is served on an ephemeral loopback port, so these checks do not
touch the user's live dashboard on port 8766. No network leaves the machine.
"""

from __future__ import annotations

import json
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from unittest.mock import patch

from brain.web_dashboard import _Handler

_FAKE_STATUS = {
    "ok": True, "total": 3, "healthy": 2, "checked": 3,
    "broken": [{"name": "demo_broken", "reason": "missing_callable",
                "fix_hint": "restore module from snapshot"}],
}


class RoadmapDashboardRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The real registry import takes ~30s; patch only its data source so
        # this test covers route wiring, JSON shape, and HTML rendering fast.
        cls.registry_patch = patch("roadmap.tool_health.collect_status",
                                   return_value=dict(_FAKE_STATUS))
        cls.registry_patch.start()
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)
        cls.registry_patch.stop()

    def _get(self, path):
        url = f"http://127.0.0.1:{self.port}{path}"
        with urllib.request.urlopen(url, timeout=30) as resp:
            return resp.status, resp.headers.get("Content-Type", ""), resp.read()

    def test_tool_health_api(self):
        status, ctype, body = self._get("/api/tool-health")
        self.assertEqual(status, 200)
        self.assertIn("application/json", ctype)
        data = json.loads(body.decode("utf-8"))
        self.assertTrue(data["ok"])
        self.assertGreaterEqual(data["total"], 1)
        self.assertIn("fix_plan", data)

    def test_audit_viewer_api(self):
        status, _, body = self._get("/api/audit-viewer")
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertTrue(data["ok"])
        self.assertIsInstance(data["summary"], dict)
        self.assertIsInstance(data["entries"], list)

    def test_tool_health_ui(self):
        status, ctype, body = self._get("/ui-tool-health")
        self.assertEqual(status, 200)
        self.assertIn("text/html", ctype)
        self.assertIn(b"<table>", body)
        self.assertIn(b"demo_broken", body)

    def test_audit_viewer_ui(self):
        status, _, body = self._get("/ui-audit-viewer")
        self.assertEqual(status, 200)
        self.assertIn(b"Audit log viewer", body)

    def test_roadmap_index_ui(self):
        status, _, body = self._get("/ui-roadmap")
        self.assertEqual(status, 200)
        self.assertIn(b"/ui-tool-health", body)
        self.assertIn(b"/ui-audit-viewer", body)


if __name__ == "__main__":
    unittest.main()
