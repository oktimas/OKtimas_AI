"""Browser Layer v1.1 — offline unit tests (koi browser launch nahi hota).

Sirf module-level helpers test hain jo browser ke bagair chal sakte hain:
score_match, _locator_strategies, cookie_ok, cookie_path, _parse_secs.
Browser-launch wale paths quality_engine golden suite ke bagair covered
nahi hain yahan — wo live/manual smoke hain.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.browser_layer import (  # noqa: E402
    _locator_strategies,
    _parse_secs,
    cookie_ok,
    cookie_path,
    score_match,
)


class TestScoreMatch(unittest.TestCase):
    def test_exact_is_top_score(self):
        self.assertEqual(score_match("Login", "login"), 100)

    def test_startswith_and_contains(self):
        self.assertEqual(score_match("log", "login"), 80)
        self.assertEqual(score_match("in", "Login"), 60)

    def test_no_match_or_empty(self):
        self.assertEqual(score_match("zzz", "login"), 0)
        self.assertEqual(score_match("", "login"), 0)
        self.assertEqual(score_match("login", ""), 0)
        self.assertEqual(score_match(None, None), 0)


class TestLocatorStrategies(unittest.TestCase):
    def test_exact_button_first(self):
        s = _locator_strategies("Log in")
        self.assertGreaterEqual(len(s), 4)
        self.assertEqual(s[0], ("role-button-exact", "Log in"))

    def test_case_difference_adds_lower_strategy(self):
        kinds = [k for k, _ in _locator_strategies("LOGIN")]
        self.assertIn("role-text-lower-exact", kinds)

    def test_already_lower_skips_lower_strategy(self):
        kinds = [k for k, _ in _locator_strategies("login")]
        self.assertNotIn("role-text-lower-exact", kinds)

    def test_empty_name_never_crashes(self):
        s = _locator_strategies("")
        self.assertGreaterEqual(len(s), 2)


class TestCookiesValidator(unittest.TestCase):
    GOOD = {"cookies": [{"domain": ".example.com", "name": "sid",
                         "value": "x"}], "origins": []}

    def test_valid_storage_state(self):
        self.assertTrue(cookie_ok(self.GOOD))

    def test_bad_shapes_rejected(self):
        self.assertFalse(cookie_ok(None))
        self.assertFalse(cookie_ok("x"))
        self.assertFalse(cookie_ok({"origins": []}))          # cookies missing
        self.assertFalse(cookie_ok({"cookies": "x"}))         # type ghalat
        self.assertFalse(cookie_ok({"cookies": ["sid"]}))     # cookie dict nahi
        self.assertFalse(cookie_ok({"cookies": [{"domain": "", "name": "a"}]}))
        toolong = {"cookies": [{"domain": "d", "name": "n"}] * 501}
        self.assertFalse(cookie_ok(toolong))                  # MAX_COOKIES


class TestCookiePath(unittest.TestCase):
    def test_safe_chars_kept(self):
        p = cookie_path("daraz log-in 2")
        self.assertEqual(os.path.basename(p), "daraz_log-in_2.json")

    def test_traversal_neutralized(self):
        base = os.path.basename(cookie_path("../evil/x"))
        # "../evil/x" → 3 kharab chars (., ., /) → 3 underscores
        self.assertEqual(base, "___evil_x.json")
        self.assertNotIn("..", base)
        self.assertNotIn("/", base)
        self.assertNotIn("\\", base)

    def test_empty_name_falls_back(self):
        self.assertTrue(cookie_path("").endswith("default.json"))

    def test_very_long_name_clamped(self):
        base = os.path.basename(cookie_path("x" * 100))
        self.assertLessEqual(len(base), 64 + len(".json"))


class TestWaitParse(unittest.TestCase):
    def test_valid_values(self):
        self.assertEqual(_parse_secs(20), 20.0)
        self.assertEqual(_parse_secs("2.5"), 2.5)

    def test_invalid_falls_to_default(self):
        self.assertEqual(_parse_secs(""), 15.0)
        self.assertEqual(_parse_secs(None), 15.0)
        self.assertEqual(_parse_secs("abc"), 15.0)
        self.assertEqual(_parse_secs(-5, default=10.0), 10.0)

    def test_maximum_clamped(self):
        self.assertEqual(_parse_secs(500), 90.0)


if __name__ == "__main__":
    unittest.main()
