"""Agent-100 pack — remaining blueprint Next items, offline."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import agent_100 as a100


class A100Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self._env = {k: os.environ.get(k) for k in (
            "OKTIMAS_AGENT100_STATE", a100.WEBCAM_ENV)}
        os.environ["OKTIMAS_AGENT100_STATE"] = str(
            Path(self.tmp.name) / "state.json")
        os.environ.pop(a100.WEBCAM_ENV, None)

    def tearDown(self):
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class CommsTests(A100Case):
    def test_draft_hold_and_queue(self):
        r = a100.comms_draft("discord", "hello dost")
        self.assertIn("HOLD", r)
        q = a100.comms_queue()
        self.assertIn("hello dost", q)
        self.assertIn("c001", q)

    def test_sms_never_sends(self):
        a100.comms_draft("sms", "ping")
        out = a100.comms_send("c001")
        self.assertIn("BLOCKED", out)

    def test_discord_composer_not_post(self):
        a100.comms_draft("discord", "ping")
        out = a100.comms_send("c001")
        self.assertIn("COMPOSER", out)
        self.assertIn("auto-post NAHI", out)

    def test_bad_channel(self):
        self.assertIn("❌", a100.comms_draft("fax", "x"))

    def test_len_cap(self):
        self.assertIn("❌", a100.comms_draft("sms", "x" * 200))


class StyleTests(A100Case):
    def test_sensitive_hold(self):
        out = a100.style_reply("send me the bank otp")
        self.assertIn("HOLD", out)
        self.assertIn("sensitive", out.lower())

    def test_thanks(self):
        out = a100.style_reply("thanks bhai")
        self.assertIn("Anytime", out)


class ZepTests(A100Case):
    def test_as_of_window(self):
        a100.zep_add("school", "class 8", "2026-01-01", "2026-06-01")
        a100.zep_add("school", "class 9", "2026-06-02", "")
        jan = a100.zep_as_of("2026-03-01", "school")
        self.assertIn("class 8", jan)
        self.assertNotIn("class 9", jan)
        nov = a100.zep_as_of("2026-11-12", "school")
        self.assertIn("class 9", nov)


class TimingTests(A100Case):
    def test_set_get_clamp(self):
        self.assertIn("2500ms", a100.timing_set("https://Dawn.com/news", 2500))
        self.assertEqual(a100.timing_get("dawn.com"), 2500)
        self.assertEqual(a100.timing_get("other.test"), a100.DEFAULT_DELAY_MS)
        self.assertIn("50ms", a100.timing_set("x.com", 1))
        self.assertIn("❌", a100.timing_set("http://bad host", 100))


class WebcamTests(A100Case):
    def test_default_deny(self):
        self.assertIn("DENY", a100.webcam_capture())
        self.assertIn("OFF", a100.webcam_status())

    def test_enable_needs_env_and_confirm(self):
        self.assertIn("confirm", a100.webcam_enable(""))
        self.assertIn("env", a100.webcam_enable("yes"))
        os.environ[a100.WEBCAM_ENV] = "1"
        self.assertIn("ENABLED", a100.webcam_enable("yes"))
        self.assertIn("CAPTURE PLAN", a100.webcam_capture())
        a100.webcam_disable()
        self.assertIn("DENY", a100.webcam_capture())


class SkySweScoreTests(A100Case):
    def test_skyvern_plan(self):
        p = a100.skyvern_plan("buy milk page")
        self.assertIn("PLAN", p)
        self.assertIn("password", p)

    def test_score_honest(self):
        s = a100.score()
        self.assertIn("100/100", s)
        self.assertIn("25/100", s)
        self.assertIn("WORLD GAPS", s)
        self.assertEqual(a100.personal_blueprint_pct(), 100)
        self.assertEqual(a100.world_mission_pct(), 25)

    def test_swe_status(self):
        out = a100.swe_status()
        self.assertIn("SWE", out)

    def test_dispatcher(self):
        self.assertIsNone(a100.handle_agent100_command("hello"))
        self.assertIn("SCORECARD", a100.handle_agent100_command(
            "agent100 score", "agent100 score"))
        self.assertIn("HOLD", a100.handle_agent100_command(
            "agent100 draft discord | ping", "agent100 draft discord | ping"))


class RegistryTests(unittest.TestCase):
    def test_tool_registered(self):
        from brain.tool_registry import TOOLS
        self.assertIn("agent100", TOOLS)


if __name__ == "__main__":
    unittest.main()
