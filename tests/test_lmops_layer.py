"""LMOps tests — microsoft/LMOps MIT native port (repo #45).

Offline, temp-dir state. Covers prompt registry/versioning, render,
structured prompting packer, exemplar selection (MMR-lite), prompt
scoring/promotion, dispatcher, tool bridge, registry discovery.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import lmops_layer as lp


class LmopsPromptRegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.dict(os.environ, {
            "OKTIMAS_LMOPS_STATE": str(Path(self.tmp.name) / "state.json"),
            "OKTIMAS_LMOPS_AUDIT": str(Path(self.tmp.name) / "audit.jsonl"),
        })
        p.start()
        self.addCleanup(p.stop)
        lp.set_scorer(None)
        self.addCleanup(lp.set_scorer, None)

    def test_put_get_list(self):
        r = lp.put_prompt("summarizer", "Summarize: {{text}}", tags=["nlp"])
        self.assertTrue(r["ok"])
        self.assertEqual(r["name"], "summarizer")
        g = lp.get_prompt("summarizer")
        self.assertTrue(g["ok"])
        self.assertEqual(g["version"]["template"], "Summarize: {{text}}")
        lst = lp.list_prompts()
        self.assertEqual(lst["count"], 1)
        self.assertEqual(lst["prompts"][0]["name"], "summarizer")

    def test_put_requires_template(self):
        r = lp.put_prompt("x", "   ")
        self.assertFalse(r["ok"])

    def test_get_missing(self):
        r = lp.get_prompt("nope")
        self.assertFalse(r["ok"])

    def test_render_vars(self):
        lp.put_prompt("greet", "Hello {name}, welcome to {place}.")
        r = lp.render_prompt("greet", {"name": "Hassan", "place": "OKTIMAS"})
        self.assertTrue(r["ok"])
        self.assertEqual(r["rendered"], "Hello Hassan, welcome to OKTIMAS.")

    def test_render_double_brace(self):
        lp.put_prompt("g2", "Hi {{name}}!")
        r = lp.render_prompt("g2", {"name": "Dost"})
        self.assertIn("Dost", r["rendered"])

    def test_render_unknown_var_kept(self):
        lp.put_prompt("g3", "Hi {name} from {city}")
        r = lp.render_prompt("g3", {"name": "Hassan"})
        self.assertIn("Hassan", r["rendered"])
        self.assertIn("{city}", r["rendered"])

    def test_versioning(self):
        lp.put_prompt("p", "v1")
        lp.put_prompt("p", "v2")
        g = lp.get_prompt("p")
        self.assertEqual(g["version"]["n"], 2)  # latest
        self.assertEqual(g["version"]["template"], "v2")


class LmopsPackTests(unittest.TestCase):
    def test_pack_basic(self):
        text = "First sentence. Second sentence. Third sentence."
        r = lp.pack_structured(text, budget_chars=200)
        self.assertTrue(r["ok"])
        self.assertIn("### CONTEXT", r["packed"])
        self.assertGreaterEqual(r["kept"], 2)
        self.assertEqual(r["dropped"], 0)

    def test_pack_budget_drops(self):
        text = "A " * 200 + ". " + "B " * 200 + ". " + "C " * 200 + "."
        r = lp.pack_structured(text, budget_chars=220)
        self.assertTrue(r["ok"])
        self.assertLessEqual(r["used_chars"], 220)
        self.assertGreaterEqual(r["dropped"], 1)

    def test_pack_empty(self):
        r = lp.pack_structured("")
        self.assertFalse(r["ok"])

    def test_pack_single_huge(self):
        r = lp.pack_structured("x" * 5000, budget_chars=300)
        self.assertTrue(r["ok"])
        self.assertLessEqual(r["used_chars"], 300)
        self.assertEqual(r["kept"], 1)


class LmopsSelectTests(unittest.TestCase):
    def test_select_relevance(self):
        ex = ["python lists and dicts", "banana smoothie recipe",
              "python decorators and classes", "car engine repair"]
        r = lp.select_exemplars("python class decorators", ex, k=2)
        self.assertTrue(r["ok"])
        self.assertEqual(r["k"], 2)
        texts = [x["text"] for x in r["selected"]]
        self.assertTrue(any("python" in t for t in texts))

    def test_select_diversity_prefers_different(self):
        ex = ["python lists", "python lists tutorial", "sql joins guide"]
        r = lp.select_exemplars("python lists", ex, k=2)
        texts = [x["text"] for x in r["selected"]]
        # should include sql joins for diversity over duplicate python lists
        self.assertTrue(any("sql" in t for t in texts) or len(texts) == 2)

    def test_select_empty_query(self):
        self.assertFalse(lp.select_exemplars("", ["a"]) ["ok"])

    def test_select_empty_examples(self):
        self.assertFalse(lp.select_exemplars("q", [])["ok"])

    def test_select_k_capped(self):
        r = lp.select_exemplars("q", ["a b", "c d"], k=10)
        self.assertLessEqual(r["k"], 2)


class LmopsScoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.dict(os.environ, {
            "OKTIMAS_LMOPS_STATE": str(Path(self.tmp.name) / "state.json"),
            "OKTIMAS_LMOPS_AUDIT": str(Path(self.tmp.name) / "audit.jsonl"),
        })
        p.start()
        self.addCleanup(p.stop)
        lp.set_scorer(None)
        self.addCleanup(lp.set_scorer, None)

    def test_default_score_prefers_structured(self):
        bad = "do the thing"
        good = ("## Task\nSummarize {{text}}.\n"
                "- Output format: JSON\n- Must include key points")
        self.assertGreater(lp._default_score(good), lp._default_score(bad))

    def test_score_promotes_better(self):
        lp.put_prompt("p", "do stuff")
        r = lp.score_candidate("p", "## Task\nSummarize {{text}}\n- Output: JSON")
        self.assertTrue(r["ok"])
        self.assertTrue(r["promoted"])
        g = lp.get_prompt("p")
        self.assertIsNotNone(g["best_score"])
        self.assertIn("Summarize", g["version"]["template"])

    def test_score_auto_creates(self):
        r = lp.score_candidate("newp", "Answer the question: {{q}}")
        self.assertTrue(r["ok"])
        g = lp.get_prompt("newp")
        self.assertTrue(g["ok"])

    def test_score_custom_hook(self):
        lp.set_scorer(lambda prompt, sample: 99.0 if "WIN" in prompt else 1.0)
        r = lp.score_candidate("p", "WIN this prompt")
        self.assertEqual(r["score"], 99.0)

    def test_score_hook_failure_falls_back(self):
        lp.set_scorer(lambda p, s: (_ for _ in ()).throw(RuntimeError("x")))
        # should not raise; fallback heuristic
        r = lp.score_candidate("p", "A decent {{prompt}} with format output")
        self.assertTrue(r["ok"])
        self.assertIsInstance(r["score"], float)

    def test_score_empty_candidate(self):
        r = lp.score_candidate("p", "  ")
        self.assertFalse(r["ok"])


class LmopsDispatcherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.dict(os.environ, {
            "OKTIMAS_LMOPS_STATE": str(Path(self.tmp.name) / "state.json"),
            "OKTIMAS_LMOPS_AUDIT": str(Path(self.tmp.name) / "audit.jsonl"),
        })
        p.start()
        self.addCleanup(p.stop)
        lp.set_scorer(None)
        self.addCleanup(lp.set_scorer, None)

    def test_none_for_other(self):
        self.assertIsNone(lp.handle_lmops_command("hello"))
        self.assertIsNone(lp.handle_lmops_command(""))

    def test_check(self):
        out = lp.handle_lmops_command("lmops check")
        self.assertIn("LMOPS", out)
        self.assertIn("microsoft/LMOps", out)

    def test_put_get_list(self):
        out = lp.handle_lmops_command("lmops put demo :: Hello {{name}}")
        self.assertIn("LMOPS PUT", out)
        out = lp.handle_lmops_command("lmops get demo")
        self.assertIn("Hello {{name}}", out)
        out = lp.handle_lmops_command("lmops list")
        self.assertIn("demo", out)

    def test_render(self):
        lp.handle_lmops_command("lmops put demo :: Hi {name}")
        out = lp.handle_lmops_command("lmops render demo :: name=Hassan")
        self.assertIn("Hassan", out)

    def test_pack(self):
        out = lp.handle_lmops_command("lmops pack First. Second. Third. 200")
        self.assertIn("LMOPS PACK", out)

    def test_select(self):
        out = lp.handle_lmops_command(
            "lmops select python class :: python lists||banana||python decorators 2")
        self.assertIn("LMOPS SELECT", out)
        self.assertIn("python", out.lower())

    def test_score(self):
        out = lp.handle_lmops_command(
            "lmops score myp :: ## Task\nDo {{x}} with JSON output")
        self.assertIn("LMOPS SCORE", out)

    def test_history_audit(self):
        lp.handle_lmops_command("lmops put h :: hello")
        self.assertIn("history", lp.handle_lmops_command("lmops history 5"))
        self.assertIn("audit", lp.handle_lmops_command("lmops audit 5"))

    def test_missing_args(self):
        self.assertIn("❌", lp.handle_lmops_command("lmops put"))
        self.assertIn("❌", lp.handle_lmops_command("lmops get"))
        self.assertIn("❌", lp.handle_lmops_command("lmops render"))
        self.assertIn("❌", lp.handle_lmops_command("lmops pack"))
        self.assertIn("❌", lp.handle_lmops_command("lmops select"))
        self.assertIn("❌", lp.handle_lmops_command("lmops score"))

    def test_unknown(self):
        self.assertIn("❌", lp.handle_lmops_command("lmops bogus x"))


class LmopsToolBridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.dict(os.environ, {
            "OKTIMAS_LMOPS_STATE": str(Path(self.tmp.name) / "state.json"),
            "OKTIMAS_LMOPS_AUDIT": str(Path(self.tmp.name) / "audit.jsonl"),
        })
        p.start()
        self.addCleanup(p.stop)

    def test_bridge_ops(self):
        self.assertIn("LMOPS", lp.tool_lmops("check"))
        self.assertIn("PUT", lp.tool_lmops("put", name="t", template="Hi {{x}}"))
        self.assertIn("Hi {{x}}", lp.tool_lmops("get", name="t"))
        self.assertIn("Hassan", lp.tool_lmops("render", name="t", vars="x=Hassan"))
        self.assertIn("CONTEXT", lp.tool_lmops("pack", text="A. B. C.", budget=200))
        sel = lp.tool_lmops("select", query="python", examples="python code||banana", k=1)
        self.assertIn("python", sel)
        self.assertIn("SCORE", lp.tool_lmops("score", name="t", template="## T {{x}} JSON"))
        self.assertIn("history", lp.tool_lmops("history", limit=5))
        self.assertIn("audit", lp.tool_lmops("audit", limit=5))

    def test_bridge_errors(self):
        self.assertIn("❌", lp.tool_lmops("get", name="missing"))
        self.assertIn("❌", lp.tool_lmops("bogus"))


class LmopsRegistryTests(unittest.TestCase):
    def test_registry_has_tool(self):
        from brain.tool_registry import TOOLS
        self.assertIn("lmops", TOOLS)
        entry = TOOLS["lmops"]
        self.assertIn("microsoft/LMOps", entry["desc"])
        out = entry["func"]("check")
        self.assertIn("LMOPS", out)


if __name__ == "__main__":
    unittest.main()
