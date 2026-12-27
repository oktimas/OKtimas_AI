"""Empire hints inside the agent loop (MasterBrain.think).

Proves three things:
  1. `empire_hint.planner_hint` is quiet for ordinary chat and specific for real tasks
  2. the block names tools that actually exist in the registry, with a real op
  3. MasterBrain.think() puts the block into the prompt (and skips it when vague)
"""
from __future__ import annotations

import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import empire_hint as eh  # noqa: E402


class HintTests(unittest.TestCase):
    def setUp(self):
        eh.clear_cache()

    def test_quiet_for_ordinary_chat(self):
        for text in ("kya haal hai bhai", "hi", "thank you", "aaj mausam kaisa hai"):
            self.assertEqual(eh.planner_hint(text), "", text)

    def test_specific_for_real_tasks(self):
        cases = {
            "prune a model with wanda sparsity": "sparsity",
            "find contaminated benchmark items in my eval set": "contamination",
            "compute personalised pagerank over a knowledge graph": "ppr",
            "simulate spiking neurons with lif": "lif",
        }
        for task, op in cases.items():
            hint = eh.planner_hint(task)
            self.assertIn("[EMPIRE TOOLS", hint, task)
            self.assertIn("op `%s`" % op, hint, task)

    def test_suggested_tools_exist_and_accept_the_op(self):
        from brain.tool_registry import TOOLS
        routes = eh.suggest("evict kv cache entries with h2o policy", 2)
        self.assertTrue(routes)
        import importlib
        for route in routes:
            key = "empire_" + eh._slug_id(route["slug"])
            self.assertIn(key, TOOLS, route["slug"])
            mod = importlib.import_module("brain.empire_%s_integration" % eh._slug_id(route["slug"]))
            info = getattr(mod, "%s_get_info" % eh._slug_id(route["slug"]))()
            self.assertTrue(info.get("available"), key)
            self.assertIn(route["op"], info.get("ops", []), route["op"])
            demo = TOOLS[key]["func"](op="demo")     # real call path, sample inputs
            self.assertTrue(demo.get("ok"), "%s demo" % key)

    def test_cache_and_robustness(self):
        first = eh.planner_hint("grade a math answer numerically")
        second = eh.planner_hint("grade a math answer numerically")
        self.assertEqual(first, second)
        for weird in (None, 3, "", "   ", "x" * 5000, {"a": 1}):
            self.assertIn(eh.planner_hint(weird), ("",), "no exception for %r" % (weird,))


class MasterBrainPromptTests(unittest.TestCase):
    """think() must include the empire block only when it is confident."""

    def _prompt_for(self, command):
        import brain.master_brain as mb
        captured = {}

        def fake_ask(prompt):
            captured["prompt"] = prompt
            return {"understood": "t", "is_question": False, "steps": [], "answer": "ok"}

        with mock.patch.object(mb, "universal_llm", mock.Mock(ask=fake_ask)):
            mb.MasterBrain().think(command)
        return captured.get("prompt", "")

    def test_prompt_contains_empire_block_for_real_task(self):
        prompt = self._prompt_for("prune a model with wanda sparsity")
        self.assertIn("[EMPIRE TOOLS", prompt)
        self.assertIn("empire_locuslab_wanda", prompt)
        self.assertIn("12. [EMPIRE TOOLS]", prompt)

    def test_prompt_stays_clean_for_chat(self):
        prompt = self._prompt_for("kya haal hai bhai")
        self.assertNotIn("tool `empire_", prompt)   # no concrete suggestion
        self.assertIn("12. [EMPIRE TOOLS] section", prompt)  # rule text only


if __name__ == "__main__":
    unittest.main(verbosity=2)
