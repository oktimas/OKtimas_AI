"""Telegram Layer v1.0 — offline unit tests (koi network nahi).

Sirf module-level pure helpers: _parse_env_token (token format guard),
_norm_chat (username/index resolve), _add_chat (chat-map + cap),
telegram_command router shapes (offline paths only). Live getUpdates/
sendMessage paths manual smoke hain (send = approval + cap + verify).
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import telegram_layer as tl  # noqa: E402


VALID_ENV = "TELEGRAM_BOT_TOKEN=123456789:AAAbbbb-CCCC_x99999991234"


class TestTokenGuard(unittest.TestCase):
    def test_valid_token_detected(self):
        tok = tl._parse_env_token(VALID_ENV)
        self.assertTrue(tok.startswith("123456789:AA"))

    def test_quoted_token_accepted(self):
        tok = tl._parse_env_token('TELEGRAM_BOT_TOKEN="123456789:AAAbbbb-CCCC_x99999991234"')
        self.assertIsNotNone(tok)

    def test_bad_token_rejected(self):
        self.assertIsNone(tl._parse_env_token("TELEGRAM_BOT_TOKEN=hello"))
        self.assertIsNone(tl._parse_env_token("TELEGRAM_BOT_TOKEN=1:2"))
        self.assertIsNone(tl._parse_env_token("GROQ_KEY=abc"))

    def test_missing_env_none(self):
        self.assertIsNone(tl._parse_env_token(""))
        self.assertIsNone(tl._parse_env_token(None))

    def test_mask_never_leaks_full(self):
        m = tl._mask("123456789:AAAbbbb-CCCC_x99999991234")
        self.assertNotIn("123456789:AAAbbbb", m)
        self.assertTrue(m.startswith("…"))


class TestNormChat(unittest.TestCase):
    CHATS = {"@hassan": {"chat_id": 111, "username": "hassan"},
             "Family": {"chat_id": 222, "username": ""}}

    def test_by_username_case_insensitive(self):
        self.assertEqual(tl._norm_chat("@HASSAN", self.CHATS),
                         {"chat_id": 111, "label": "@hassan"})

    def test_by_index_sorted(self):
        self.assertEqual(tl._norm_chat("1", self.CHATS),
                         {"chat_id": 111, "label": "@hassan"})
        self.assertEqual(tl._norm_chat("2", self.CHATS),
                         {"chat_id": 222, "label": "Family"})

    def test_out_of_range_and_garbage(self):
        self.assertIsNone(tl._norm_chat("99", self.CHATS))
        self.assertIsNone(tl._norm_chat("garbage", self.CHATS))
        self.assertIsNone(tl._norm_chat("", self.CHATS))

    def test_unknown_username_none(self):
        self.assertIsNone(tl._norm_chat("@koi-aur", self.CHATS))


class TestAddChat(unittest.TestCase):
    def test_username_wins_as_handle(self):
        grew = tl._add_chat({}, 777, "Dost Bot", "dostbot")
        self.assertIn("@dostbot", grew)
        self.assertEqual(grew["@dostbot"]["chat_id"], 777)

    def test_title_fallback(self):
        grew = tl._add_chat({}, 888, "Family Group", "")
        self.assertIn("Family Group", grew)

    def test_no_label_no_write(self):
        same = {}
        self.assertEqual(tl._add_chat(same, 1, "", ""), {})


class TestRouterShapes(unittest.TestCase):
    def test_help_offline(self):
        out = tl.telegram_command("")
        self.assertIn("tg status", out)
        self.assertIn("tg draft", out)

    def test_status_without_token_is_helpful(self):
        # token file real nahi hoti (env mein token na ho to helpful error)
        out = tl.telegram_command("status")
        self.assertTrue(isinstance(out, str) and out)


if __name__ == "__main__":
    unittest.main()
