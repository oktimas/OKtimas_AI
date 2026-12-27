"""Vision Layer tests — OmniParser/UI-TARS/Agent-S/cua patterns."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import vision_layer as vl


class ParseTests(unittest.TestCase):
    def test_classify_buttons_inputs_links(self):
        ocr = ("Sign in\nEmail:\nPassword:\nhttps://help.example.com\n"
               "File Edit View Help\nWelcome to the dashboard overview page")
        r = vl.parse_screen(ocr)
        self.assertIn("(button)", r)
        self.assertIn("(input)", r)
        self.assertIn("(link)", r)
        self.assertIn("(menu)", r)

    def test_empty_screen_fails_gracefully(self):
        self.assertIn("❌", vl.parse_screen(""))
        self.assertIn("❌", vl.parse_screen("x"))

    def test_numbered_output(self):
        r = vl.parse_screen("Sign in\nCancel\nSubmit form now please")
        self.assertIn("[1]", r)
        self.assertIn("[2]", r)


class SuggestTests(unittest.TestCase):
    def test_login_plan(self):
        r = vl.suggest_actions("login to my gmail account")
        self.assertIn("username", r.lower())
        self.assertIn("password", r.lower())
        self.assertIn("Sign in", r)

    def test_search_plan(self):
        r = vl.suggest_actions("search for quantum laptops")
        self.assertIn("search input", r)

    def test_generic_fallback(self):
        r = vl.suggest_actions("make me a sandwich out of thin air xyz")
        self.assertIn("Parse screen", r)
        self.assertIn("Verify result", r)

    def test_requires_goal(self):
        self.assertIn("❌", vl.suggest_actions("do"))


class DispatcherTests(unittest.TestCase):
    def test_actions_list(self):
        r = vl.handle_vision_command("vision actions")
        self.assertIn("click", r)
        self.assertIn("hotkey", r)

    def test_non_vision_returns_none(self):
        self.assertIsNone(vl.handle_vision_command("aos hire q"))

    def test_unknown_subcommand(self):
        self.assertIn("vision commands",
                      vl.handle_vision_command("vision bogus"))


if __name__ == "__main__":
    unittest.main()
