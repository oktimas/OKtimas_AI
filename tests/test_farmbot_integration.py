"""Offline tests — FarmBot (repo #57) API client + sequence builder."""
from __future__ import annotations

import io
import unittest
import urllib.error
from unittest.mock import patch

from brain import farmbot_integration as fb


class FakeResponse:
    def __init__(self, payload: bytes, status: int = 200):
        self._payload = payload
        self.status = status

    def read(self, n=-1):
        return self._payload if n < 0 else self._payload[:n]

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class MetadataTests(unittest.TestCase):
    def test_info_mit(self) -> None:
        info = fb.info()
        self.assertEqual(info["number"], 57)
        self.assertEqual(info["repo"], "https://github.com/FarmBot/Farmbot-Web-App")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("farmbot_sequence", info["native_tools"])
        # only presence booleans are reported, never the token value
        self.assertIsInstance(info["env_present"]["FARM_BOT_TOKEN"], bool)


class StepBuilderTests(unittest.TestCase):
    def test_move(self) -> None:
        out = fb.build_move(100, 200, 0, 50)
        self.assertTrue(out["ok"], out)
        step = out["step"]
        self.assertEqual(step["kind"], "move_absolute")
        self.assertEqual(step["args"]["location"]["args"]["x"], 100.0)
        self.assertEqual(step["args"]["speed"], 50.0)

    def test_move_validation(self) -> None:
        self.assertFalse(fb.build_move(-1, 0, 0)["ok"])
        self.assertFalse(fb.build_move("abc", 0, 0)["ok"])
        self.assertFalse(fb.build_move(0, 0, 0, speed=0)["ok"])

    def test_write_pin(self) -> None:
        out = fb.build_write_pin(13, 0, 1)
        self.assertTrue(out["ok"])
        self.assertEqual(out["step"]["args"]["pin_number"], 13)
        self.assertFalse(fb.build_write_pin(99)["ok"])
        self.assertFalse(fb.build_write_pin(1, 5)["ok"])

    def test_wait(self) -> None:
        self.assertEqual(fb.build_wait(500)["step"]["args"]["milliseconds"], 500)
        self.assertFalse(fb.build_wait(-1)["ok"])
        self.assertFalse(fb.build_wait("x")["ok"])


class SequenceTests(unittest.TestCase):
    def test_build_sequence(self) -> None:
        move = fb.build_move(10, 20, 0)["step"]
        wait = fb.build_wait(100)["step"]
        out = fb.build_sequence("Water plants", [move, wait])
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["steps"], 2)
        self.assertEqual(out["sequence"]["name"], "Water plants")
        self.assertEqual(out["sequence"]["body"][0]["kind"], "move_absolute")

    def test_build_sequence_validation(self) -> None:
        self.assertFalse(fb.build_sequence("", [])["ok"])
        self.assertFalse(fb.build_sequence("x", "nope")["ok"])
        self.assertFalse(fb.build_sequence("x", [{"args": {}}])["ok"])
        self.assertFalse(fb.build_sequence("x", ["bad"])["ok"])

    def test_validate_sequence(self) -> None:
        good = {"name": "S", "body": [{"kind": "wait", "args": {"milliseconds": 1}}]}
        self.assertTrue(fb.validate_sequence(good)["ok"])
        self.assertFalse(fb.validate_sequence({"name": "", "body": []})["ok"])
        self.assertFalse(fb.validate_sequence({"name": "S", "body": "no"})["ok"])
        self.assertFalse(fb.validate_sequence({"name": "S", "body": ["no"]})["ok"])


class NetworkGateTests(unittest.TestCase):
    def test_get_requires_network(self) -> None:
        out = fb.request("GET", "/api/devices")
        self.assertFalse(out["ok"])
        self.assertIn("allow_network=True", out["error"])

    def test_write_requires_approval(self) -> None:
        out = fb.request("POST", "/api/sequences", {"name": "x"}, allow_network=True)
        self.assertFalse(out["ok"])
        self.assertIn("approved=True", out["error"])

    def test_missing_token(self) -> None:
        with patch.dict("os.environ", {}, clear=True):
            out = fb.request("GET", "/api/devices", allow_network=True)
        self.assertFalse(out["ok"])
        self.assertIn("FARM_BOT_TOKEN", out["error"])

    def test_validation(self) -> None:
        self.assertFalse(fb.request("TRACE", "/x", allow_network=True)["ok"])
        self.assertFalse(fb.request("GET", "api/devices", allow_network=True)["ok"])
        self.assertFalse(fb.request("GET", "/x", base_url="http://insecure",
                                    allow_network=True)["ok"])


class RequestTests(unittest.TestCase):
    def test_get_with_fake_opener(self) -> None:
        calls = []

        def opener(req, timeout=20):
            calls.append((req.method, req.full_url))
            return FakeResponse(b'{"id": 1, "name": "bot"}')

        with patch.dict("os.environ", {"FARM_BOT_TOKEN": "test-token"}):
            out = fb.request("GET", "/api/devices/1", allow_network=True, opener=opener)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["result"]["name"], "bot")
        self.assertEqual(calls[0][0], "GET")

    def test_http_error_is_structured(self) -> None:
        def opener(req, timeout=20):
            raise urllib.error.HTTPError(req.full_url, 401, "Unauthorized", {}, io.BytesIO(b""))

        with patch.dict("os.environ", {"FARM_BOT_TOKEN": "test-token"}):
            out = fb.request("GET", "/api/devices", allow_network=True, opener=opener)
        self.assertFalse(out["ok"])
        self.assertEqual(out["status"], 401)

    def test_approved_write_with_fake(self) -> None:
        def opener(req, timeout=20):
            return FakeResponse(b'{"ok": true}', status=201)

        with patch.dict("os.environ", {"FARM_BOT_TOKEN": "test-token"}):
            out = fb.request("POST", "/api/sequences", {"name": "S"},
                             allow_network=True, approved=True, opener=opener)
        self.assertTrue(out["ok"])
        self.assertEqual(out["status"], 201)


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        self.assertTrue(fb.tool_move(0, 0, 0)["ok"])
        self.assertTrue(fb.tool_sequence("S", [fb.build_wait(1)["step"]])["ok"])
        self.assertFalse(fb.tool_request("GET", "/api/x")["ok"])
        self.assertEqual(fb.tool_info()["name"], "FarmBot")


if __name__ == "__main__":
    unittest.main()
