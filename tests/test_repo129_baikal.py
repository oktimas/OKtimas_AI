"""Safe Baikal adapter test with real loopback HTTP; no PHP Baikal claim."""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
import unittest

from brain import repo129_baikal as repo129


class Handler(BaseHTTPRequestHandler):
    def _respond(self):
        body = b"<multistatus xmlns='DAV:'/>"
        self.send_response(207)
        self.send_header("Content-Type", "application/xml; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_PROPFIND(self):
        self._respond()

    def do_GET(self):
        self._respond()

    def log_message(self, *args):
        return


class Repo129BaikalTests(unittest.TestCase):
    def test_metadata_gpl3_only_and_honest_runtime(self) -> None:
        info = repo129.info()
        self.assertEqual(info["number"], 129)
        self.assertEqual(info["license"], "GPL-3.0-only")
        self.assertEqual(info["package"], "sabre/baikal")
        self.assertTrue(info["service_required"])
        self.assertIn("no real Baikal runtime tested", info["runtime_status"])

    def test_real_loopback_http_and_no_remote(self) -> None:
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_address[1]}"
            result = repo129.request_baikal(base, "PROPFIND", "/", body="<propfind/>", depth="0")
            self.assertTrue(result["ok"], result)
            self.assertEqual(result["status"], 207)
            self.assertIn("multistatus", result["body"])
            self.assertEqual(result["url"], base + "/")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)
        result = repo129.tool_request(base_url=base, method="GET", path="/")
        self.assertFalse(result["ok"])

    def test_rejects_remote_credentials_and_injection_without_leaking_password(self) -> None:
        for base in ["http://example.com", "http://localhost.evil", "http://user:pass@127.0.0.1", "http://127.0.0.1@example.com"]:
            with self.subTest(base=base):
                result = repo129.tool_request(base_url=base, method="GET", path="/")
                self.assertFalse(result["ok"])
        result = repo129.tool_request(base_url="http://127.0.0.1", method="GET", path="/https://example.com", password="secret")
        self.assertFalse(result["ok"])
        self.assertNotIn("secret", str(result))
        result = repo129.tool_request(base_url="http://127.0.0.1", method="CONNECT", path="/")
        self.assertFalse(result["ok"])


if __name__ == "__main__":
    unittest.main()
