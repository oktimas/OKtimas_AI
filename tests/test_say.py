"""Say layer tests — 'bas bolo' (offline, patched stores)."""
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import say


class RememberFactTests(unittest.TestCase):
    def test_user_facts(self):
        cases = [
            ("mera favorite khana biryani hai", "user", "favorite_food",
             "biryani"),
            ("meri umar 14 hai", "user", "age", "14"),
            ("mera naam Hassan Ali hai", "user", "name", "hassan ali"),
            ("meri favorite color black hai", "user", "favorite_color",
             "black"),
        ]
        for text, entity, key, value in cases:
            f = say.remember_fact(text)
            self.assertIsNotNone(f, text)
            self.assertEqual(f["entity"], entity)
            self.assertEqual(f["key"], key)
            self.assertEqual(f["value"], value)

    def test_entity_facts(self):
        f = say.remember_fact("papa ka phone number 03001234567 hai")
        self.assertIsNotNone(f)
        self.assertEqual(f["entity"], "father")
        self.assertEqual(f["key"], "phone")
        self.assertEqual(f["value"], "03001234567")
        f2 = say.remember_fact("meri sister ka naam Ayesha hai")
        self.assertIsNotNone(f2)
        self.assertEqual(f2["entity"], "sister")
        self.assertEqual(f2["key"], "name")

    def test_non_facts_rejected(self):
        for t in ("aaj mausam acha hai", "pc battery check karo", "salam",
                  "mera laptop slow hai", "", "hi"):
            self.assertIsNone(say.remember_fact(t), t)


class IntentTests(unittest.TestCase):
    def test_recall_intent(self):
        for t in ("mera favorite khana kya hai?", "kya yaad rakha tha tune?",
                  "papa ka phone number kya hai?", "kya yaad hai mujhe?"):
            self.assertTrue(say.recall_intent(t), t)
        for t in ("pdf merge kaise karun", "battery kitni hai"):
            self.assertFalse(say.recall_intent(t), t)

    def test_skill_intent(self):
        for t in ("pdf merge kaise karun", "how do I deploy docker",
                  "presentation banane ka tareeqa"):
            self.assertTrue(say.skill_intent(t), t)
        for t in ("salam", "aaj mausam kaisa hai"):
            self.assertFalse(say.skill_intent(t), t)


class SayExecTests(unittest.TestCase):
    def setUp(self):
        self._patches = [
            patch("brain.memory_hub.write",
                  return_value={"ok": True, "id": "t1"}),
            patch("brain.master_memory.memory_engine.save_fact",
                  return_value=True),
        ]
        for p in self._patches:
            p.start()
            self.addCleanup(p.stop)

    def test_explicit_remember(self):
        out = say.say_exec("yaad rakho: kal 9 baje meeting hai")
        self.assertIn("✅ Yaad rakh liya", out)
        self.assertIn("kal 9 baje meeting hai", out)

    def test_fact_sentence_writes(self):
        out = say.say_exec("mera favorite khana biryani hai")
        self.assertIn("✅ Yaad rakh liya", out)
        self.assertIn("favorite_food", out)
        self.assertIn("Facts store", out)

    def test_recall_with_fact_hit(self):
        with patch("brain.memory_hub.recall",
                   return_value={"query": "q", "hits": [
                       {"text": "user ka favorite_food: biryani",
                        "id": "1", "backends": ["core"], "score": 1.0}],
                       "ok": ["core"], "errors": [], "sec": 0.1}):
            out = say.say_exec("mera favorite khana kya hai?")
        self.assertIn("YE MILA", out)
        self.assertIn("biryani", out)

    def test_recall_miss_honest(self):
        with patch("brain.memory_hub.recall",
                   return_value={"query": "q", "hits": [], "ok": [],
                                 "errors": [], "sec": 0.1}), \
             patch("brain.master_memory.memory_engine.get_all_facts",
                   return_value=[]):
            out = say.say_exec("mera favorite khana kya hai?")
        self.assertIn("Kuch yaad nahi aaya", out)

    def test_skill_ambiguous_shows_options(self):
        with patch("brain.skill_hub.pick", return_value={
                "name": "pdf", "confident": False, "risk": "clean",
                "candidates": [
                    {"name": "pdf", "description": "pdf toolkit"},
                    {"name": "pdf-fill", "description": "pdf forms"}]}):
            out = say.say_exec("pdf merge kaise karun")
        self.assertIn("kaunsi kholun", out)
        self.assertIn("pdf", out)

    def test_skill_confident_returns_directive(self):
        with patch("brain.skill_hub.pick", return_value={
                "name": "pdf", "confident": True, "risk": "clean",
                "candidates": [{"name": "pdf", "description": "d"}]}), \
             patch("brain.skill_hub.activate",
                   return_value={"name": "pdf", "directive": "📖 SKILL — pdf"}):
            out = say.say_exec("pdf merge kaise karun")
        self.assertIn("📖 SKILL", out)

    def test_pass_through_none(self):
        for t in ("salam", "weather kaisa hai", "hahaha funny",
                  "x" * 400, "", None):
            self.assertIsNone(say.say_exec(t), t)


class ToolTests(unittest.TestCase):
    def test_tool_say_never_raises(self):
        for t in ("", "salam", "yaad rakho: test baat lambi kaafi hai",
                  "meri umar 14 hai", "x" * 500):
            self.assertIsInstance(say.tool_say(t), str)
        self.assertIn("SAY LAYER", say.tool_say(""))
        self.assertIn("SAY LAYER", say.check_view())


if __name__ == "__main__":
    unittest.main()
