"""MAF pattern layer tests — middleware/handoff/declarative YAML."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import maf_layer as maf


class MiddlewareTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(maf, "STATE_FILE",
                         str(Path(self.tmp.name) / "maf.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_redact_middleware_masks_secrets(self):
        with patch("brain.universal_llm.universal_llm",
                   create=True) as m:
            m.ask = lambda p: "ok"
            ctx = maf.run_middleware_chain(
                "demo", "my api_key=sk-abc123 and password=hunter2",
                ["redact_secrets"])
        self.assertNotIn("sk-abc123", ctx["prompt"])
        self.assertIn("[REDACTED]", ctx["prompt"])

    def test_logging_records_both_stages(self):
        with patch("brain.universal_llm.universal_llm",
                   create=True) as m:
            m.ask = lambda p: "hi"
            ctx = maf.run_middleware_chain("demo", "hello", ["logging"])
        self.assertIn("request_log", ctx["meta"])
        self.assertIn("response_log", ctx["meta"])

    def test_rate_limit_blocks_after_10(self):
        with patch("brain.universal_llm.universal_llm",
                   create=True) as m:
            m.ask = lambda p: "x"
            results = [maf.run_middleware_chain(
                "busy", "spam", ["rate_limit"]) for _ in range(12)]
        blocked = [r for r in results if r.get("blocked")]
        self.assertTrue(blocked)
        self.assertIn("rate_limit", blocked[0]["blocked"])


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(maf, "STATE_FILE",
                         str(Path(self.tmp.name) / "maf.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_code_task_handoff_to_coder(self):
        r = maf.triage_and_handoff("fix the login bug in auth")
        self.assertIn("coder", r)
        s = maf._load()
        self.assertEqual(s["handoffs"][-1]["to"], "coder")

    def test_research_handoff(self):
        r = maf.triage_and_handoff("research EV market trends")
        self.assertIn("researcher", r)

    def test_requires_task(self):
        self.assertIn("❌", maf.triage_and_handoff("do"))


class YamlTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_yaml_agent_runs_with_middleware(self):
        yml = Path(self.tmp.name) / "agent.yaml"
        yml.write_text(
            "name: tester\ninstructions: test things\n"
            "middleware:\n  - redact_secrets\n", encoding="utf-8")
        with patch("brain.universal_llm.universal_llm",
                   create=True) as m:
            m.ask = lambda p: "answer"
            r = maf.run_yaml_agent(str(yml), "key=secret123 summarize")
        self.assertIn("tester", r)
        self.assertIn("[REDACTED]", r)

    def test_yaml_missing_shows_demo(self):
        r = maf.run_yaml_agent("nonexistent.yaml", "hello world")
        self.assertIn("DEMO DECLARATIVE", r)

    def test_yaml_requires_name(self):
        bad = Path(self.tmp.name) / "bad.yaml"
        bad.write_text("instructions: no name here\n", encoding="utf-8")
        self.assertIn("❌", maf.run_yaml_agent(str(bad), "hi"))


class DispatcherTests(unittest.TestCase):
    def test_routing(self):
        self.assertIsNone(maf.handle_maf_command("aos hire z"))
        with patch("brain.universal_llm.universal_llm",
                   create=True) as m:
            m.ask = lambda p: "resp"
            self.assertIn("MIDDLEWARE", maf.handle_maf_command(
                "maf middleware coder hello"))
        self.assertIn("MAF REGISTRY", maf.handle_maf_command("maf list"))
        self.assertIn("maf commands", maf.handle_maf_command("maf bogus"))


if __name__ == "__main__":
    unittest.main()
