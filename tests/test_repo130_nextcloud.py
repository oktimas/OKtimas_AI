"""Safe Nextcloud adapter test; no real Nextcloud PHP runtime claim."""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
import unittest

from brain import repo130_nextcloud as repo130


class Handler(BaseHTTPRequestHandler):
    def _respond(self):
        body = b'{"ocs":{"meta":{"status":"ok"},"data":{}}}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._respond()

    def log_message(self, *args):
        return


class Repo130NextcloudTests(unittest.TestCase):
    def test_metadata_agpl_and_honest_runtime(self) -> None:
        info = repo130.info()
        self.assertEqual(info["number"], 130)
        self.assertEqual(info["license"], "AGPL-3.0-or-later")
        self.assertTrue(info["service_required"])
        self.assertIn("no real Nextcloud", info["runtime_status"])

    def test_real_loopback_and_remote_opt_in(self) -> None:
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_address[1]}"
            result = repo130.request_nextcloud(base, "GET", "/ocs/v2.php/cloud/capabilities", ocs_api_request=True, auth_mode="bearer", token="secret-token")
            self.assertTrue(result["ok"], result)
            self.assertIn('"status":"ok"', result["body"])
            self.assertNotIn("secret-token", str(result))
            remote = repo130.tool_request(base_url="https://nextcloud.example", method="GET", path="/")
            self.assertFalse(remote["ok"])
            insecure_remote = repo130.tool_request(base_url="http://nextcloud.example", method="GET", path="/", allow_remote=True)
            self.assertFalse(insecure_remote["ok"])
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_rejects_injection_credentials_and_unknown_method(self) -> None:
        base = "http://127.0.0.1"
        for path in ["https://example.com", "//example.com", "/a/../b", "/a?x=1", "/a#x", "/a\\b"]:
            with self.subTest(path=path):
                self.assertFalse(repo130.tool_request(base_url=base, method="GET", path=path)["ok"])
        result = repo130.tool_request(base_url="http://user:pass@127.0.0.1", method="GET", path="/")
        self.assertFalse(result["ok"])
        self.assertNotIn("pass", str(result))
        result = repo130.tool_request(base_url=base, method="CONNECT", path="/")
        self.assertFalse(result["ok"])


if __name__ == "__main__":
    unittest.main()
