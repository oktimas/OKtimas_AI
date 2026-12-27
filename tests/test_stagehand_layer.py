"""Stagehand pattern layer tests."""
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import stagehand_layer as sh


class StagehandTests(unittest.TestCase):
    def test_act_click_intent(self):
        with patch.object(sh, "_engine") as fake:
            eng = fake.return_value
            eng.click_text.return_value = "✅ Clicked 'Sign in'"
            r = sh.act("click the Sign in button")
        eng.click_text.assert_called_once_with("Sign in button")
        self.assertIn("Clicked", r)

    def test_act_type_intent(self):
        with patch.object(sh, "_engine") as fake:
            eng = fake.return_value
            eng.fill.return_value = "✅ Filled search"
            r = sh.act("type quantum laptop in search box")
        eng.fill.assert_called_once_with("search box", "quantum laptop")
        self.assertIn("Filled", r)

    def test_act_fallback_is_click(self):
        with patch.object(sh, "_engine") as fake:
            eng = fake.return_value
            eng.click_text.return_value = "✅ ok"
            sh.act("login button")
        eng.click_text.assert_called_once_with("login button")

    def test_act_requires_prompt(self):
        self.assertIn("❌", sh.act("x"))

    def test_extract_llm(self):
        with patch.object(sh, "_engine") as fake, \
             patch("brain.universal_llm.universal_llm", create=True) as m:
            fake.return_value.get_text.return_value = "Price: $1,299"
            m.ask = lambda p: "$1,299"
            r = sh.extract("product price")
        self.assertIn("$1,299", r)

    def test_observe_delegates_to_map(self):
        with patch.object(sh, "_engine") as fake:
            eng = fake.return_value
            eng.element_map.return_value = "[1] <button>"
            r = sh.observe()
        self.assertIn("[1]", r)

    def test_dispatcher(self):
        self.assertIsNone(sh.handle_stagehand("aos hire z"))
        self.assertIn("stage commands", sh.handle_stagehand("stage bogus"))


if __name__ == "__main__":
    unittest.main()
