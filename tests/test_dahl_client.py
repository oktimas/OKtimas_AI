import json
import os
import sys
import tempfile
import unittest
import urllib.error
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.dahl_client import (DahlClient, available, base_url, model,
                              models, strip_reasoning, llm_extractor)


class DahlClientTests(unittest.TestCase):
    def setUp(self):
        # The client now falls back to the project .env, so key-absence tests
        # must isolate from the real file to stay deterministic.
        import brain.dahl_client as dc
        self._dc = dc
        self._cache, self._file = dc._env_cache, dc._ENV_FILE
        self._tmp = tempfile.mkdtemp()
        dc._env_cache = {}
        dc._ENV_FILE = os.path.join(self._tmp, "absent.env")

    def tearDown(self):
        self._dc._env_cache = self._cache
        self._dc._ENV_FILE = self._file

    def test_available_false_without_key(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DAHL_API_KEY", None)
            self.assertFalse(available())

    def test_env_file_fills_missing_key(self):
        path = os.path.join(self._tmp, ".env")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("# comment line\nexport DAHL_API_KEY=from-file\n"
                     "DAHL_BASE_URL='http://file.example/v1'\n")
        with patch.dict(os.environ, {}, clear=False), \
                patch.object(self._dc, "_ENV_FILE", path), \
                patch.object(self._dc, "_env_cache", None):
            os.environ.pop("DAHL_API_KEY", None)
            os.environ.pop("DAHL_BASE_URL", None)
            self.assertTrue(available())
            self.assertEqual(base_url(), "http://file.example/v1")

    def test_process_env_wins_over_env_file(self):
        path = os.path.join(self._tmp, ".env")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("DAHL_API_KEY=from-file\n")
        with patch.dict(os.environ, {"DAHL_API_KEY": "from-env"}, clear=False), \
                patch.object(self._dc, "_ENV_FILE", path), \
                patch.object(self._dc, "_env_cache", None):
            self.assertEqual(DahlClient().key, "from-env")

    def test_chat_returns_none_without_key(self):
        c = DahlClient(key="")
        self.assertIsNone(c.chat([{"role": "user", "content": "hi"}]))

    def test_chat_parses_response(self):
        c = DahlClient(key="k", base="http://x/v1")
        resp = {"choices": [{"message": {"content": "hello"}}]}
        cm = MagicMock()
        cm.__enter__.return_value.read.return_value = json.dumps(resp).encode()
        with patch("urllib.request.urlopen", return_value=cm):
            out = c.chat([{"role": "user", "content": "hi"}])
        self.assertEqual(out, "hello")

    def test_chat_returns_none_on_http_error(self):
        c = DahlClient(key="k", base="http://x/v1")
        with patch("urllib.request.urlopen", side_effect=urllib.error.HTTPError(
                "u", 402, "Payment Required", {}, None)):
            out = c.chat([{"role": "user", "content": "hi"}])
        self.assertIsNone(out)

    def test_extract_facts_parses_json(self):
        c = DahlClient(key="k", base="http://x/v1")
        resp = {"choices": [{"message": {"content": '[{"subject":"hassan","predicate":"works_at","object":"oktimas"}]'}}]}
        cm = MagicMock()
        cm.__enter__.return_value.read.return_value = json.dumps(resp).encode()
        with patch("urllib.request.urlopen", return_value=cm):
            facts = c.extract_facts("I work at OKTIMAS", "hassan")
        self.assertEqual(len(facts), 1)
        self.assertEqual(facts[0]["predicate"], "works_at")

    def test_extract_facts_empty_on_failure(self):
        c = DahlClient(key="k", base="http://x/v1")
        with patch("urllib.request.urlopen", side_effect=Exception("boom")):
            self.assertEqual(c.extract_facts("hi", "hassan"), [])

    def test_extract_facts_handles_code_fence(self):
        c = DahlClient(key="k", base="http://x/v1")
        content = "```json\n[{\"subject\":\"a\",\"predicate\":\"likes\",\"object\":\"b\"}]\n```"
        resp = {"choices": [{"message": {"content": content}}]}
        cm = MagicMock()
        cm.__enter__.return_value.read.return_value = json.dumps(resp).encode()
        with patch("urllib.request.urlopen", return_value=cm):
            facts = c.extract_facts("x", "u")
        self.assertEqual(len(facts), 1)

    def test_summarize_returns_text(self):
        c = DahlClient(key="k", base="http://x/v1")
        resp = {"choices": [{"message": {"content": "A short summary."}}]}
        cm = MagicMock()
        cm.__enter__.return_value.read.return_value = json.dumps(resp).encode()
        with patch("urllib.request.urlopen", return_value=cm):
            out = c.summarize([{"role": "user", "content": "hi"}])
        self.assertEqual(out, "A short summary.")

    def test_llm_extractor_fallback(self):
        # with no key, returns []
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DAHL_API_KEY", None)
            self.assertEqual(llm_extractor("hi", "u"), [])

    def test_tool_dahl_check(self):
        from brain.dahl_client import tool_dahl
        out = tool_dahl("check")
        self.assertIn("DAHL CLIENT", out)

    # ---- v1.1 hardening: reasoning traces, failover, 429 ----
    def test_strip_reasoning_removes_closed_block(self):
        self.assertEqual(strip_reasoning("<" + "think>musing<" + "/think>DAHL OK"),
                         "DAHL OK")

    def test_strip_reasoning_drops_unclosed_trace(self):
        # Truncated reasoning must never be returned as an answer.
        self.assertEqual(strip_reasoning("<" + "think>still thinking about it"), "")

    def test_strip_reasoning_passthrough(self):
        self.assertEqual(strip_reasoning("plain answer"), "plain answer")
        self.assertEqual(strip_reasoning(""), "")

    def test_models_primary_first(self):
        with patch.dict(os.environ, {"DAHL_MODEL": "custom/model"}, clear=False):
            chain = models()
        self.assertEqual(chain[0], "custom/model")
        self.assertIn("deepseek-ai/DeepSeek-V4-Flash-0731", chain)
        self.assertEqual(len(chain), len(set(chain)))

    def test_models_env_chain(self):
        env = {"DAHL_MODEL": "a/one", "DAHL_MODELS": "a/one, b/two"}
        with patch.dict(os.environ, env, clear=False):
            self.assertEqual(models(), ["a/one", "b/two"])

    def test_chat_falls_over_to_next_model(self):
        c = DahlClient(key="k", base="http://x/v1", mdl="m1")
        resp = {"choices": [{"message": {"content": "second model"},
                             "finish_reason": "stop"}]}
        cm = MagicMock()
        cm.__enter__.return_value.read.return_value = json.dumps(resp).encode()
        with patch.dict(os.environ, {"DAHL_MODELS": "m1,m2"}, clear=False):
            with patch("urllib.request.urlopen",
                       side_effect=[urllib.error.HTTPError("u", 500, "boom", {}, None), cm]):
                out = c.chat([{"role": "user", "content": "hi"}])
        self.assertEqual(out, "second model")
        self.assertEqual(c.last_model, "m2")

    def test_chat_retries_bigger_budget_after_reasoning_truncation(self):
        c = DahlClient(key="k", base="http://x/v1", mdl="reasoner")
        first = {"choices": [{"message": {"content": "<" + "think>hmm"},
                              "finish_reason": "length"}]}
        second = {"choices": [{"message": {"content": "final answer"},
                               "finish_reason": "stop"}]}
        cm1, cm2 = MagicMock(), MagicMock()
        cm1.__enter__.return_value.read.return_value = json.dumps(first).encode()
        cm2.__enter__.return_value.read.return_value = json.dumps(second).encode()
        with patch("urllib.request.urlopen", side_effect=[cm1, cm2]) as u:
            out = c.chat([{"role": "user", "content": "hi"}], max_tokens=64)
        self.assertEqual(out, "final answer")
        self.assertEqual(u.call_count, 2)

    def test_chat_retries_once_on_429(self):
        c = DahlClient(key="k", base="http://x/v1", mdl="busy")
        resp = {"choices": [{"message": {"content": "ok now"},
                             "finish_reason": "stop"}]}
        cm = MagicMock()
        cm.__enter__.return_value.read.return_value = json.dumps(resp).encode()
        with patch("urllib.request.urlopen",
                   side_effect=[urllib.error.HTTPError("u", 429, "busy", {}, None), cm]), \
                patch("brain.dahl_client.time.sleep", return_value=None):
            out = c.chat([{"role": "user", "content": "hi"}])
        self.assertEqual(out, "ok now")


if __name__ == "__main__":
    unittest.main()