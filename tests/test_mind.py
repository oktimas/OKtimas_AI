"""OKTIMAS MIND tests — offline (fake LLM, temp journal)."""
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import mind


def fake_llm_factory(synth_by_marker):
    """Har perspective + synth ke liye fake LLM (marker se pehchano)."""
    def llm(prompt, json_mode=True):
        for marker, out in synth_by_marker.items():
            if marker in prompt:
                return json.loads(json.dumps(out))
        return {"points": ["point sach"], "top_concern": "risk"}
    return llm


class MindEnv(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self._p1 = patch.dict(os.environ, {
            "OKTIMAS_MIND_JOURNAL": os.path.join(self.tmp.name, "j.jsonl"),
            "OKTIMAS_MIND_AUDIT": os.path.join(self.tmp.name, "a.jsonl"),
            "OKTIMAS_SKILL_AUTO": "0",  # planner hint na chale (offline)
            "OKTIMAS_MIND_RETRIEVE": "0",  # hubs offline rakho (unit test)
        })
        self._p2 = patch("brain.memory_hub.recall",
                         return_value={"query": "q", "hits": [], "ok": [],
                                       "errors": [], "sec": 0.0})
        # Deterministic offline LLM: a unit test must never hit a real provider.
        self._p3 = patch("brain.universal_llm.universal_llm.ask",
                         return_value=None)
        self._p4 = patch("brain.universal_llm.universal_llm.health_report",
                         return_value="providers: offline (test)")
        self._p1.start()
        self._p2.start()
        self._p3.start()
        self._p4.start()
        self.addCleanup(self._p1.stop)
        self.addCleanup(self._p2.stop)
        self.addCleanup(self._p3.stop)
        self.addCleanup(self._p4.stop)


class ModelSelectTests(MindEnv):
    def test_triggers(self):
        ms = mind.select_models("paisa invest karna hai risk ke sath")
        names = [m["name"] for m in ms]
        self.assertTrue(any("margin" in n or "asymmetry" in n or "barbell" in n
                            or "risk" in n for n in names))
        self.assertTrue(len(ms) <= 6)

    def test_default_when_no_trigger(self):
        ms = mind.select_models("xyzzy blorp")
        self.assertTrue(ms)  # default set

    def test_decide_includes_reversibility(self):
        names = [m["name"] for m in mind.select_models("faisla karo", "decide")]
        self.assertIn("reversibility", names)


class ThinkTests(MindEnv):
    def test_full_pipeline_with_fake_llm(self):
        synth = {
            "harsh reviewer": {"verdict": "revise", "issues": ["i1", "i2"]},
            '"options"': {"bottom_line": "A karo", "recommendation": "A",
                          "confidence": 72, "biggest_risk": "x",
                          "premortem": "y", "next_action": "z"},
        }
        r = mind.think("trading app decide karo", mode="decide",
                       llm=fake_llm_factory(synth))
        self.assertTrue(r["ok"])
        self.assertEqual(r["mode"], "decide")
        self.assertIn("decision_id", r)
        self.assertTrue(r["models_used"])
        self.assertTrue(r["perspectives"])
        self.assertTrue(r["critiqued"])  # deep default: critique chala
        # journal entry bani
        rows = mind.journal_list()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["id"], r["decision_id"])

    def test_fast_depth_shorter(self):
        calls = []

        def llm(prompt, json_mode=True):
            calls.append(prompt)
            return {"points": ["x"], "top_concern": "y"}

        mind.think("app banani hai", depth="fast", llm=llm)
        self.assertEqual(len(calls), 4)  # 3 perspectives + 1 synth, no critique

    def test_llm_down_gives_skeleton(self):
        def dead(prompt, json_mode=True):
            return None
        r = mind.think("kya karna chahiye?", llm=dead)
        self.assertTrue(r.get("skeleton"))
        self.assertTrue(r["models"])
        self.assertIn("LLM down", r["note"])

    def test_empty_question(self):
        self.assertFalse(mind.think("   ")["ok"])

    def test_critique_revise_loop(self):
        state = {"n": 0}

        def llm(prompt, json_mode=True):
            if '"options"' in prompt:
                state["n"] += 1
                return {"bottom_line": "draft-%d" % state["n"],
                        "recommendation": "A", "confidence": 50}
            if "harsh reviewer" in prompt:
                return {"verdict": "revise",
                        "issues": ["i1", "i2"]}
            return {"points": ["p"], "top_concern": "c"}

        r = mind.think("faisla?", mode="decide", llm=llm)
        self.assertEqual(r["bottom_line"], "draft-2")  # revise pass chala


class JournalTests(MindEnv):
    def test_postmortem_and_lessons(self):
        synth = {'"milestones"': {"goal": "g", "milestones": [],
                                  "first_action": "a", "risks": [],
                                  "measure": "m"}}
        r = mind.plan("app 2 hafte mein", llm=fake_llm_factory(synth))
        did = r["decision_id"]
        pm = mind.postmortem(did, "ok ho gaya",
                             llm=fake_llm_factory({
                                 '"root_cause"': {
                                     "root_cause": "r", "lesson": "L1",
                                     "should_change": "s"}}))
        self.assertTrue(pm["ok"])
        self.assertEqual(pm["lesson"], "L1")
        self.assertIn("L1", [l["lesson"] for l in mind.lessons("")])

    def test_postmortem_unknown_id(self):
        self.assertFalse(mind.postmortem("nahi-hai", "ok")["ok"])

    def test_calibration_empty_and_rated(self):
        self.assertIn("rated", mind.calibration())
        self.assertEqual(mind.calibration()["rated"], 0)


class ToolCommandTests(MindEnv):
    def test_tool_never_raises(self):
        for op, kw in [("help", {}), ("check", {}), ("think", {"question": "x"}),
                       ("decide", {"question": "x"}), ("plan", {"question": "x"}),
                       ("review", {"text": "x"}), ("rank", {"items": "a, b"}),
                       ("brainstorm", {"question": "x"}), ("journal", {}),
                       ("lessons", {}), ("calibration", {}),
                       ("postmortem", {"decision_id": "nope", "outcome": "ok"}),
                       ("providers", {}), ("models", {"question": "paisa"}),
                       ("bogus", {})]:
            out = mind.tool_mind(op=op, **kw)
            self.assertIsInstance(out, str, op)

    def test_command_dispatcher(self):
        self.assertIn("MIND", mind.handle_mind_command("mind"))
        # journal: khaali ho ya entries — dono honest jawab (🧠 se shuru)
        out = mind.handle_mind_command("mind journal")
        self.assertTrue(out.startswith("🧠"), out[:60])
        out2 = mind.handle_mind_command("mind lessons")
        self.assertTrue(out2.startswith("🧠"), out2[:60])

    def test_render_view(self):
        out = mind.tool_mind(op="decide", question="app ya skill?",
                             depth="fast") if False else None
        # render path fake-llm ke sath (upar pipeline test cover karta hai)
        synth = {'"options"': {"bottom_line": "B", "recommendation": "B",
                               "confidence": 60}}
        r = mind.think("kya?", mode="decide", llm=fake_llm_factory(synth))
        view = mind._render(r)
        self.assertIn("MIND [decide]", view)
        self.assertIn("Confidence: 60%", view)


if __name__ == "__main__":
    unittest.main()
