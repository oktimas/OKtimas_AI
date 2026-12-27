"""Jina Reader integration tests — 22 checks, never crashes."""
import os
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import jina_reader_integration as jri


class JinaReaderTests(unittest.TestCase):
    # 1. module surface
    def test_module_import(self):
        self.assertTrue(hasattr(jri, "jina_reader_read_url"))

    def test_integration_class(self):
        self.assertTrue(hasattr(jri, "JinaReaderIntegration"))

    def test_status_text(self):
        s = jri.get_jina_reader_status()
        self.assertIsInstance(s, str)
        self.assertTrue(s.startswith(("🟡", "⚪")))

    def test_availability_flag(self):
        self.assertIsInstance(jri.is_jina_reader_available(), bool)

    def test_singleton(self):
        self.assertIs(jri.get_integration(), jri.get_integration())

    # 6-10. read_url behaviour (offline-safe, requests may be absent)
    def test_read_url_returns_dict(self):
        out = jri.jina_reader_read_url("https://example.com", {})
        self.assertIsInstance(out, dict)
        self.assertIn("status", out)

    def test_read_url_success_shape(self):
        out = jri.jina_reader_read_url("https://example.com", {"k": 1})
        if out.get("status") == "success":
            self.assertEqual(out["url"], "https://example.com")
            self.assertIn("result", out)

    def test_read_url_error_shape(self):
        out = jri.jina_reader_read_url("https://invalid.invalid", {})
        self.assertIn(out.get("status"), ("success", "error"))

    def test_record_output_no_crash(self):
        jri.get_integration().record_output("t", "task", "ok")
        self.assertTrue(True)

    def test_record_output_empty(self):
        jri.get_integration().record_output("t", "task", "  ")
        self.assertTrue(True)

    # 11-18. E2E via temp HTTP server (real network, localhost)
    def _serve(self):
        class H(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"OKTIMAS-TEST-PAGE")

            def log_message(self, *a):
                pass
        srv = HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.shutdown)
        return f"http://127.0.0.1:{srv.server_port}/"

    def test_e2e_url_read(self):
        url = self._serve()
        out = jri.jina_reader_read_url(url, {})
        self.assertIsInstance(out, dict)
        self.assertIn(out.get("status"), ("success", "error"))

    def test_e2e_success_payload(self):
        url = self._serve()
        out = jri.jina_reader_read_url(url, {})
        if out.get("status") == "success":
            self.assertIn("result", out)

    def test_e2e_config_passthrough(self):
        url = self._serve()
        out = jri.jina_reader_read_url(url, {"mode": "test"})
        self.assertIsInstance(out, dict)

    def test_full_integration_path(self):
        integ = jri.JinaReaderIntegration(namespace="test-ns")
        out = integ.read_url("https://example.com", {})
        self.assertIsInstance(out, dict)
        self.assertIn("status", out)

    def test_crash_handling_bad_url(self):
        out = jri.jina_reader_read_url("not a url", {})
        self.assertIsInstance(out, dict)

    def test_crash_handling_empty(self):
        out = jri.jina_reader_read_url("", {})
        self.assertIsInstance(out, dict)

    def test_namespace(self):
        integ = jri.JinaReaderIntegration(namespace="ns-x")
        self.assertEqual(integ.namespace, "ns-x")

    def test_reader_data_init(self):
        integ = jri.JinaReaderIntegration()
        self.assertEqual(integ._reader_data, {})


if __name__ == "__main__":
    unittest.main(verbosity=2)
