"""Ollama bridge tests — server offline-safe (no real calls in tests)."""
import os
import sys
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import ollama_bridge as ob


class StatusTests(unittest.TestCase):
    def test_server_down_message(self):
        with patch.object(ob, "_get", side_effect=ConnectionError("refused")):
            r = ob.server_status()
        self.assertIn("nahi chal raha", r)
        self.assertIn("ollama.com", r)

    def test_server_up_lists_models(self):
        with patch.object(ob, "_get", return_value={
            "models": [{"name": "llama3.2:3b", "size": 2_000_000_000,
                        "modified_at": "2026-01-01T00:00:00Z"}]}):
            r = ob.server_status()
        self.assertIn("RUNNING", r)
        self.assertIn("llama3.2:3b", r)

    def test_models_list_sorted(self):
        with patch.object(ob, "_get", return_value={"models": [
            {"name": "zeta", "size": 1, "modified_at": ""},
            {"name": "alpha", "size": 1, "modified_at": ""}]}):
            r = ob.models_list()
        self.assertIn("alpha", r.splitlines()[1])


class PullTests(unittest.TestCase):
    def test_pull_requires_model(self):
        self.assertIn("❌", ob.pull_model(""))

    def test_pull_success(self):
        with patch("urllib.request.urlopen") as mock_open:
            mock_resp = MagicMock()
            mock_resp.read.return_value = b'{"status": "success"}'
            mock_resp.__enter__ = MagicMock(return_value=mock_resp)
            mock_resp.__exit__ = MagicMock(return_value=False)
            mock_open.return_value = mock_resp
            r = ob.pull_model("llama3.2:3b")
        self.assertIn("✅", r)

    def test_pull_http_error(self):
        import urllib.error
        # urlopen khud HTTPError raise kare (read par nahi — urljoin context)
        with patch("urllib.request.urlopen",
                   side_effect=urllib.error.HTTPError(
                       "url", 404, "nf", None, None)):
            r = ob.pull_model("ghost-model")
        self.assertIn("❌", r)
        self.assertIn("exist", r)


class AskTests(unittest.TestCase):
    def test_ask_requires_both(self):
        self.assertIn("❌", ob.ask("", "q"))
        self.assertIn("❌", ob.ask("model", ""))

    def test_ask_success(self):
        with patch.object(ob, "_post", return_value={
                "response": "jawab ye hai", "eval_count": 42}):
            r = ob.ask("llama3.2", "sawal")
        self.assertIn("jawab ye hai", r)
        self.assertIn("42 tokens", r)

    def test_ask_with_system(self):
        with patch.object(ob, "_post", return_value={"response": "ok"}) as m:
            ob.ask("m", "q", system="You are OKTIMAS")
        self.assertEqual(m.call_args[0][1]["system"], "You are OKTIMAS")


class WireTests(unittest.TestCase):
    def test_wire_requires_model(self):
        self.assertIn("❌", ob.wire_provider(""))

    def test_wire_smoke_fail(self):
        with patch.object(ob, "_post", side_effect=ConnectionError("down")):
            r = ob.wire_provider("llama3.2")
        self.assertIn("❌", r)

    def test_wire_success_sets_env(self):
        with patch.object(ob, "_post", return_value={"response": "hi"}):
            r = ob.wire_provider("llama3.2:3b")
        self.assertIn("WIRED", r)
        self.assertEqual(os.environ.get("OKTIMAS_LOCAL_LLM"),
                         "ollama:llama3.2:3b")
        os.environ.pop("OKTIMAS_LOCAL_LLM", None)


class DispatcherTests(unittest.TestCase):
    def test_non_ollama_returns_none(self):
        self.assertIsNone(ob.handle_ollama_command("aos hire z"))

    def test_status_route(self):
        with patch.object(ob, "server_status", return_value="status-here"):
            r = ob.handle_ollama_command("ollama status")
        self.assertEqual(r, "status-here")

    def test_unknown_subcommand(self):
        r = ob.handle_ollama_command("ollama bogus")
        self.assertIn("ollama", r.lower())


if __name__ == "__main__":
    unittest.main()
