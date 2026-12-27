"""Offline tests — gaming/CRM batch 10 (python-chess #117, Monica #49)."""
from __future__ import annotations

import unittest

from brain import monica_integration as monica
from brain import python_chess_integration as chess_i

START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
MATE_FEN = "rnb1kbnr/pppp1ppp/8/4p3/6Pq/5P2/PPPPP2P/RNBQKBNR w KQkq - 1 3"

PGN = """[Event "Test"]
[White "Hassan"]
[Black "Engine"]
[Result "1-0"]

1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 1-0
"""

CONTACTS = [
    {"id": 1, "first_name": "Ali", "last_name": "Khan", "birthdate": "2010-06-15"},
    {"id": 2, "first_name": "Sara", "last_name": "Ahmed", "birthdate": "2011-01-05"},
    {"id": 3, "first_name": "Bilal", "last_name": "", "nickname": "Bil"},
]

TODAY = "2024-06-10"


class ChessTests(unittest.TestCase):
    def test_fen_start(self) -> None:
        out = chess_i.fen_summary(START_FEN)
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["valid"])
        self.assertEqual(out["turn"], "white")
        self.assertEqual(out["legal_moves"], 20)
        self.assertFalse(out["is_check"])
        self.assertEqual(out["pieces"]["white_p"], 8)

    def test_fen_mate(self) -> None:
        out = chess_i.fen_summary(MATE_FEN)
        self.assertTrue(out["valid"])
        self.assertTrue(out["is_checkmate"])
        self.assertTrue(out["is_game_over"])
        self.assertEqual(out["legal_moves"], 0)

    def test_fen_invalid(self) -> None:
        self.assertFalse(chess_i.fen_summary("")["ok"])
        out = chess_i.fen_summary("not a fen")
        self.assertFalse(out["ok"])

    def test_pgn(self) -> None:
        out = chess_i.parse_pgn(PGN)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 1)
        game = out["games"][0]
        self.assertEqual(game["white"], "Hassan")
        self.assertEqual(game["result"], "1-0")
        self.assertEqual(game["moves"], 6)

    def test_pgn_errors(self) -> None:
        self.assertFalse(chess_i.parse_pgn(42)["ok"])
        self.assertFalse(chess_i.parse_pgn("")["ok"])


class MonicaTests(unittest.TestCase):
    def test_normalize(self) -> None:
        rec = monica.normalize_contact(CONTACTS[0])
        self.assertEqual(rec["first_name"], "Ali")
        self.assertEqual(rec["birthday"], "2010-06-15")
        rec2 = monica.normalize_contact({"information": {"first_name": "X", "email": "x@y.z"}})
        self.assertEqual(rec2["email"], "x@y.z")
        self.assertFalse(monica.tool_contact("bad")["ok"])

    def test_birthdays(self) -> None:
        out = monica.birthdays_upcoming(CONTACTS, now=TODAY, days=30)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 1)  # Ali 2024-06-15 within 5 days
        self.assertEqual(out["upcoming"][0]["in_days"], 5)
        out2 = monica.birthdays_upcoming(CONTACTS, now=TODAY, days=365)
        names = [row["name"] for row in out2["upcoming"]]
        self.assertIn("Sara Ahmed", names)
        self.assertFalse(monica.birthdays_upcoming("nope")["ok"])


class MetadataTests(unittest.TestCase):
    def test_packages(self) -> None:
        info = chess_i.info()
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["available"])
        self.assertEqual(monica.info()["license"], "AGPL-3.0")


if __name__ == "__main__":
    unittest.main()
