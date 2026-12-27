"""Live adapters tests — hard-gated, no real network calls."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import live_adapters as L


class LiveAdaptersTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        clean = {k: "" for k in L.ENV_KEYS.values()}
        clean["OKTIMAS_LIVE_ACTION"] = "0"
        p = patch.dict(os.environ, clean)
        p.start()
        self.addCleanup(p.stop)

    def test_check_stats(self):
        self.assertIn("LIVE ADAPTERS", L.check_view())
        g = L.stats()
        self.assertEqual(g["services"], 6)
        self.assertEqual(g["mode"], "GATED LIVE")

    def test_mask(self):
        self.assertEqual(L.mask("sk-abcdef"), "sk-a…")
        self.assertEqual(L.mask("abc"), "…")
        self.assertEqual(L.mask(""), "")

    def test_gate(self):
        self.assertFalse(L.gate("yes"))
        with patch.dict(os.environ, {"OKTIMAS_LIVE_ACTION": "1"}):
            self.assertTrue(L.gate("yes"))
            self.assertFalse(L.gate("no"))

    def test_http_dry_run_no_network(self):
        r = L.http("GET", "https://example.invalid", "secret", confirm="")
        self.assertTrue(r["dry_run"])
        self.assertFalse(r.get("status"))
        self.assertIn("OKTIMAS_LIVE_ACTION", r["hint"])

    def test_http_with_confirm_no_server(self):
        with patch.dict(os.environ, {"OKTIMAS_LIVE_ACTION": "1"}):
            r = L.http("GET", "https://127.0.0.1:1/nope", confirm="yes")
        self.assertFalse(r["ok"])
        self.assertIn("error", r)

    def test_get_key_env_and_vault(self):
        with patch.dict(os.environ, {"GITHUB_TOKEN": "ghp_ABC"}):
            self.assertEqual(L.get_key("github"), "ghp_ABC")
        self.assertIsNone(L.get_key("stripe"))

    def test_key_status_masked(self):
        with patch.dict(os.environ, {"GITHUB_TOKEN": "ghp_SECRET"}):
            st = L.key_status()
        self.assertTrue(st["github"]["key"])
        self.assertEqual(st["github"]["masked"], "ghp_…")
        self.assertNotIn("SECRET", json.dumps(st))
        self.assertFalse(st["stripe"]["key"])

    def test_probe(self):
        self.assertFalse(L.probe("stripe")["ok"])
        with patch.dict(os.environ, {"STRIPE_API_KEY": "sk_test_123"}):
            p = L.probe("stripe")
            self.assertTrue(p["ok"])
            self.assertEqual(p["key"], "sk_t…")

    def test_adapters_without_keys(self):
        for fn, args in ((L.github_issue, ("o/r", "t")),
                         (L.anthropic_chat, ("hi",)),
                         (L.stripe_payment, (100,)),
                         (L.alpaca_order, ("AAPL", 1)),
                         (L.telegram_send, ("1", "hi")),
                         (L.slack_post, ("#c", "hi"))):
            with self.subTest(fn=fn.__name__):
                r = fn(*args, confirm="yes")
                self.assertFalse(r["ok"])
                self.assertIn("key", r["error"])

    def test_adapter_dry_run_with_key(self):
        with patch.dict(os.environ, {"GITHUB_TOKEN": "ghp_x"}):
            r = L.github_issue("o/r", "Title", "Body")
            self.assertTrue(r["dry_run"])
            self.assertEqual(r["method"], "POST")
            self.assertIn("/repos/o/r/issues", r["url"])
        with patch.dict(os.environ, {"STRIPE_API_KEY": "sk_x"}):
            r = L.stripe_payment(100)
            self.assertTrue(r["dry_run"])
            self.assertEqual(r["body"]["amount"], 100)

    def test_telegram_url_redaction_in_audit(self):
        with patch.dict(os.environ, {"TELEGRAM_BOT_TOKEN": "SECRETTOKEN",
                                     "OKTIMAS_LIVE_ACTION": "1"}):
            L.telegram_send("1", "hi", confirm="yes")
        rows = L._AUDIT.read_text(encoding="utf-8").splitlines()
        self.assertTrue(rows)
        self.assertNotIn("SECRETTOKEN", "".join(rows))

    def test_tool_bridge(self):
        self.assertIn("LIVE ADAPTERS", L.tool_live("check"))
        self.assertIn("github", L.tool_live("services"))
        self.assertIn("key", L.tool_live("key", text="stripe"))
        with patch.dict(os.environ, {"GITHUB_TOKEN": "ghp_x"}):
            self.assertIn("dry_run", L.tool_live("github_issue", text="o/r Title"))
        self.assertTrue(L.tool_live("bogus").startswith("❌"))

    def test_never_raises(self):
        for op in ("check", "stats", "services", "key", "probe",
                   "github_issue", "github_probe", "anthropic_chat",
                   "stripe_payment", "alpaca_order", "telegram_send",
                   "slack_post", "audit"):
            with self.subTest(op=op):
                out = L.tool_live(op, text="x")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(L.handle_live_command("other cmd"))
        self.assertIn("LIVE ADAPTERS", L.handle_live_command("live"))
        self.assertIn("github", L.handle_live_command("live services"))


if __name__ == "__main__":
    unittest.main()
