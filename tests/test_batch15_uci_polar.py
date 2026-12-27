"""Offline tests — batch 15 (Stockfish UCI #115, Polar #551)."""
from __future__ import annotations

import unittest

from brain import polar_integration as polar
from brain import stockfish_integration as uci

INFO_LINES = [
    "info depth 7 seldepth 12 multipv 1 score cp 34 nodes 12345 nps 500000 "
    "time 25 pv e2e4 e7e5 g1f3",
    "info depth 8 seldepth 14 multipv 1 score cp 28 nodes 20000 nps 600000 "
    "time 40 pv e2e4 e7e5",
    "bestmove e2e4 ponder e7e5",
]


class UciTests(unittest.TestCase):
    def test_position(self) -> None:
        out = uci.position_command(moves=["e2e4", "e7e5"])
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["command"], "position startpos moves e2e4 e7e5")
        fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
        out2 = uci.position_command(fen, ["e2e4"])
        self.assertIn("position fen", out2["command"])
        self.assertFalse(uci.position_command("bad")["ok"])
        self.assertFalse(uci.position_command(moves=["xx"])["ok"])

    def test_go(self) -> None:
        self.assertEqual(uci.go_command(depth=12)["command"], "go depth 12")
        self.assertEqual(uci.go_command(movetime_ms=1000)["command"], "go movetime 1000")
        self.assertEqual(uci.go_command()["command"], "go infinite")
        self.assertFalse(uci.go_command(depth=-1)["ok"])
        self.assertFalse(uci.go_command(depth=9999)["ok"])

    def test_parse_info(self) -> None:
        out = uci.parse_info(INFO_LINES)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["depth"], 8)
        self.assertEqual(out["score_cp"], 28)
        self.assertEqual(out["nodes"], 20000)
        self.assertEqual(out["pv"][:2], ["e2e4", "e7e5"])

    def test_bestmove(self) -> None:
        out = uci.bestmove("bestmove e2e4 ponder e7e5")
        self.assertTrue(out["ok"])
        self.assertEqual(out["move"], "e2e4")
        self.assertEqual(out["ponder"], "e7e5")
        none_out = uci.bestmove("bestmove (none)")
        self.assertTrue(none_out["none"])
        self.assertFalse(uci.bestmove("go depth 1")["ok"])


class PolarTests(unittest.TestCase):
    def test_checkout_payload(self) -> None:
        out = polar.checkout_payload("prod-1", "https://example.com/ok", 1500, "usd")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["payload"]["product_id"], "prod-1")
        self.assertEqual(out["payload"]["amount"], 1500)
        self.assertEqual(out["payload"]["currency"], "USD")
        self.assertFalse(out["live_payment"])
        self.assertIn("payload only", out["safety"])

    def test_checkout_limits(self) -> None:
        self.assertFalse(polar.checkout_payload("")["ok"])
        self.assertFalse(polar.checkout_payload("p", currency="dollar")["ok"])
        self.assertFalse(polar.checkout_payload("p", amount_cents=-5)["ok"])
        self.assertFalse(polar.checkout_payload("p", amount_cents=10**9)["ok"])
        self.assertFalse(polar.checkout_payload("p", success_url="ftp://x")["ok"])

    def test_order(self) -> None:
        rec = polar.normalize_order({"id": "o1", "status": "paid", "amount": 2000,
                                     "currency_code": "eur",
                                     "product": {"name": "Pro"}})
        self.assertEqual(rec["status"], "paid")
        self.assertEqual(rec["currency"], "EUR")
        self.assertEqual(rec["product"], "Pro")
        self.assertFalse(polar.tool_order("bad")["ok"])

    def test_url(self) -> None:
        self.assertTrue(polar.api_url("https://api.polar.sh")["ok"])
        self.assertFalse(polar.api_url("http://insecure")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(uci.info()["license"], "GPL-3.0")
        self.assertEqual(polar.info()["license"], "Apache-2.0")
        self.assertIn("Tier-3", polar.info()["safety"])


if __name__ == "__main__":
    unittest.main()
