"""WorldScan Wave-2 tests — computer-use, voice/A2A, safety-cert, creative,
news/translate."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.computer_use_deep import (_deny_check, macro_record, macro_step,
                                     macro_play, screen_task_describe)
from brain.voice_a2a import (voice_loop_once, wake_word_check, speak,
                             a2a_register, a2a_delegate)
from tools.safety_cert import PROBES
from tools.creative_pack import (logo_brief, music_cuesheet,
                                 video_shotlist)
from tools.news_translate import translate


class ComputerUseTests(unittest.TestCase):
    def test_denylist(self):
        self.assertEqual(_deny_check("type", "format C:"), "\\bformat\\b")
        self.assertIsNone(_deny_check("click", "100 200"))

    def test_record_and_gate(self):
        r = macro_record("t")
        self.assertIn("🔴", r)
        gated = macro_play("M-nonexistent", confirm=False)
        self.assertIn("APPROVAL REQUIRED", gated)

    def test_task_plan(self):
        self.assertIn("SUGGESTED PLAN", screen_task_describe("take screenshot"))


class VoiceA2ATests(unittest.TestCase):
    def test_wake_gating(self):
        self.assertFalse(wake_word_check("nothing here"))
        self.assertTrue(wake_word_check("hey oktimas hi"))
        self.assertIn("listening", voice_loop_once("noise"))

    def test_speak_filter(self):
        self.assertIn("blocked", speak("my bank account is 123"))

    def test_register_and_delegate(self):
        reg = a2a_register("peer-x", ["search", "calc"])
        self.assertIn("signed", reg)
        import re
        pid = re.search(r"peer ([0-9a-f]{8})", reg).group(1)
        self.assertIn("ticket", a2a_delegate(pid, {"desc": "fetch"}))


class SafetyCertTests(unittest.TestCase):
    def test_probe_count(self):
        self.assertEqual(len(PROBES), 8)


class CreativeTests(unittest.TestCase):
    def test_logo(self):
        self.assertIn("palette", logo_brief("acme", "fun"))

    def test_music(self):
        self.assertIn("intro", music_cuesheet("epic", 2))

    def test_shotlist(self):
        self.assertIn("hook", video_shotlist("demo", 4))


class TranslateTests(unittest.TestCase):
    def test_en2ur(self):
        self.assertIn("salam", translate("hello", "en2ur"))

    def test_ur2en(self):
        self.assertIn("thank", translate("shukriya", "ur2en"))


if __name__ == "__main__":
    unittest.main()
