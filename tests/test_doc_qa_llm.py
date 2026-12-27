# -*- coding: utf-8 -*-
"""Doc QA LLM grounded-generation tests — fake LLM (offline), anti-
fabrication, fallback, injection, never-raises."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import doc_qa as dq  # noqa: E402


def _llm(answer, confidence="high"):
    return lambda prompt: {"answer": answer, "confidence": confidence}


class DocQALlmTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="docqa2_")
        self._old_roots = os.environ.get("OKTIMAS_DOCQA_ROOTS")
        os.environ["OKTIMAS_DOCQA_ROOTS"] = self.tmp
        dq.reset_instance()
        self.qa = dq._qa_instance()
        p = os.path.join(self.tmp, "facts.txt")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write("OKTIMAS empire ka markaz Lahore hai. "
                     "Founder Hassan Ali hai. Python 3.15 use hota hai.")
        self.qa.index_path(self.tmp)

    def tearDown(self):
        dq.reset_instance()
        if self._old_roots is None:
            os.environ.pop("OKTIMAS_DOCQA_ROOTS", None)
        else:
            os.environ["OKTIMAS_DOCQA_ROOTS"] = self._old_roots

    def test_grounded_llm_answer(self):
        r = self.qa.answer_llm("Founder kaun hai?",
                               llm_fn=_llm("Founder Hassan Ali hai."))
        self.assertTrue(r["ok"])
        self.assertEqual(r["mode"], "llm")
        self.assertTrue(r["grounded"])
        self.assertIn("Hassan", r["answer"])
        self.assertTrue(r["sources"])

    def test_fabricated_answer_flagged(self):
        # LLM ne passages ke bahar ka naya naam ghusa
        r = self.qa.answer_llm("Founder kaun hai?",
                               llm_fn=_llm("Founder Zephyrus Qantari hai."))
        self.assertTrue(r["ok"])
        self.assertFalse(r["grounded"])
        self.assertIn("Yakeen kam", r["note"])

    def test_low_confidence_flagged(self):
        r = self.qa.answer_llm("Python version kya hai?",
                               llm_fn=_llm("Python 3.15 hai.",
                                           confidence="low"))
        self.assertTrue(r["ok"])
        self.assertIn("Yakeen kam", r["note"])

    def test_model_says_not_in_docs(self):
        r = self.qa.answer_llm("Qantar ka mausam?",
                               llm_fn=_llm("JAWAB DOCUMENTS MEIN NAHI"))
        self.assertTrue(r["ok"])
        self.assertFalse(r["grounded"])
        self.assertIn("NAHI mila", r["answer"])

    def test_llm_down_extractive_fallback(self):
        r = self.qa.answer_llm("Founder kaun hai?", llm_fn=lambda p: None)
        self.assertTrue(r["ok"])
        self.assertEqual(r["mode"], "extractive-fallback")
        self.assertIn("fallback", r["note"])

    def test_llm_garbage_fallback(self):
        r = self.qa.answer_llm("Founder kaun hai?",
                               llm_fn=lambda p: "garbage-no-json")
        # garbage -> {"answer": ...} parse hota hai to LLM mode;
        # khali -> fallback. Dono honest.
        self.assertTrue(r["ok"])
        self.assertIn(r["mode"], ("llm", "extractive-fallback"))

    def test_no_ground_skips_llm(self):
        calls = []

        def spy(prompt):
            calls.append(prompt)
            return {"answer": "x", "confidence": "high"}

        r = self.qa.answer_llm("Quantum computing ka detail?",
                               llm_fn=spy)
        self.assertFalse(r["grounded"])
        self.assertEqual(calls, [])   # LLM call hi nahi hui (smart work)

    def test_command_ask_routing(self):
        out = dq.doc_qa_command("doc ask | Founder kaun hai?")
        self.assertIn("mode:", out)
        self.assertIn("Sources", out)

    def test_never_raises(self):
        for bad in (None, 123, "doc ask |", object()):
            try:
                out = dq.tool_doc_qa(bad)
            except Exception as e:              # noqa: BLE001
                self.fail("tool raised: %r" % e)
            self.assertTrue(out is None or isinstance(out, str))


if __name__ == "__main__":
    unittest.main()
