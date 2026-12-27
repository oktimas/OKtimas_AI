"""Safety and response-contract tests for local inference HTTP."""

import json
import unittest
from unittest.mock import Mock, patch
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request

from brain import local_llm_http as transport


class _Response:
    def __init__(self, value):
        self.payload = value if isinstance(value, bytes) else json.dumps(value).encode()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, limit):
        return self.payload


class LocalLLMHTTPTests(unittest.TestCase):
    def test_loopback_only_and_rejects_bad_ports(self):
        self.assertEqual(
            transport.validate_loopback_base_url("http://[::1]:8000"),
            "http://[::1]:8000")
        for value in ("http://example.com:8000", "https://localhost:8000",
                      "http://localhost:70000", "http://localhost/private"):
            with self.subTest(value=value):
                with self.assertRaises(transport.LocalLLMHTTPError):
                    transport.validate_loopback_base_url(value)

    def test_local_transport_disables_proxies_and_redirects(self):
        opener = Mock()
        opener.open.return_value = None
        request = Request("http://localhost:8000/v1/models")
        with patch("brain.local_llm_http.build_opener",
                   return_value=opener) as build_opener:
            transport._open_local_request(request, 5)

        handlers = build_opener.call_args.args
        proxy = next(item for item in handlers if isinstance(item, ProxyHandler))
        redirect = next(item for item in handlers
                        if isinstance(item, HTTPRedirectHandler))
        self.assertEqual(proxy.proxies, {})
        self.assertIsNone(redirect.redirect_request(
            request, None, 302, "Found", {}, "http://example.com"))

    def test_request_encodes_payload_and_parses_object_response(self):
        response = _Response({"choices": []})
        with patch("brain.local_llm_http._open_local_request",
                   return_value=response) as open_request:
            result = transport.request_json(
                "POST", "/v1/chat/completions", "http://127.0.0.1:8000",
                5, {"model": "qwen"})

        request, timeout = open_request.call_args.args
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.full_url,
                         "http://127.0.0.1:8000/v1/chat/completions")
        self.assertEqual(json.loads(request.data), {"model": "qwen"})
        self.assertEqual(timeout, 5.0)
        self.assertEqual(result, {"choices": []})

    def test_rejects_invalid_json_non_object_and_oversized_response(self):
        for raw in (b"not-json", b"[]", b"x" * (4 * 1024 * 1024 + 1)):
            with self.subTest(size=len(raw)):
                with patch("brain.local_llm_http._open_local_request",
                           return_value=_Response(raw)):
                    with self.assertRaises(transport.LocalLLMHTTPError):
                        transport.request_json(
                            "GET", "/v1/models", "http://localhost:8000", 2)

    def test_rejects_untrusted_paths_methods_and_timeouts(self):
        for method, path, timeout in (
                ("DELETE", "/v1/models", 1),
                ("GET", "//example.com/path", 1),
                ("GET", "/v1/models", 301)):
            with self.subTest(method=method, path=path, timeout=timeout):
                with self.assertRaises(transport.LocalLLMHTTPError):
                    transport.request_json(
                        method, path, "http://localhost:8000", timeout)


if __name__ == "__main__":
    unittest.main()
