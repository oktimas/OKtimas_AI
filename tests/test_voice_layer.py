"""Voice Layer tests — livekit/pipecat/whisper/silero/smart-turn patterns."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import voice_layer as vl


class VadTurnTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(vl, "STATE_FILE",
                         str(Path(self.tmp.name) / "voice.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_energy_vad(self):
        self.assertTrue(vl.is_speech_energy([20000] * 100))   # loud
        self.assertFalse(vl.is_speech_energy([10] * 100))     # quiet
        self.assertFalse(vl.is_speech_energy([]))             # empty

    def test_silence_threshold_persisted(self):
        r = vl.set_silence(900)
        self.assertIn("900ms", r)
        self.assertEqual(vl._load()["silence_ms"], 900)

    def test_silence_bounds(self):
        self.assertIn("❌", vl.set_silence(50))
        self.assertIn("❌", vl.set_silence(9999))
        self.assertIn("❌", vl.set_silence("abc"))

    def test_smart_turn_complete_vs_active(self):
        vl.set_silence(500)
        self.assertIn("YES", vl.turn_status(600))
        self.assertIn("NO", vl.turn_status(300))


class PipelineTests(unittest.TestCase):
    def test_pipeline_lists_all_stages(self):
        r = vl.pipeline_view()
        for stage in ("vad", "turn_detect", "stt", "brain", "tts", "playback"):
            self.assertIn(stage, r)

    def test_pipeline_tts_engine_reference(self):
        r = vl.pipeline_view()
        self.assertIn("TTS engine", r)


class AgentToggleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(vl, "STATE_FILE",
                         str(Path(self.tmp.name) / "voice.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_start_stop_cycle(self):
        self.assertIn("ARMED", vl.agent_toggle(True))
        self.assertTrue(vl._load()["agent_running"])
        self.assertIn("stopped", vl.agent_toggle(False))
        self.assertFalse(vl._load()["agent_running"])

    def test_events_recorded(self):
        vl.agent_toggle(True)
        vl.agent_toggle(False)
        events = vl._load()["events"]
        self.assertEqual([e["event"] for e in events],
                         ["agent_start", "agent_stop"])


class SpeakTests(unittest.TestCase):
    def test_speak_routes_to_engine(self):
        with patch("communication.voice_stream_engine.speak_realtime",
                   return_value="spoken ok") as mock_speak:
            r = vl.speak("salaam dosto")
        mock_speak.assert_called_once_with("salaam dosto")
        self.assertIn("spoken ok", r)

    def test_speak_engine_error_handled(self):
        with patch("communication.voice_stream_engine.speak_realtime",
                   side_effect=RuntimeError("no mic")):
            r = vl.speak("test")
        self.assertIn("❌", r)

    def test_speak_empty(self):
        self.assertIn("❌", vl.speak(""))


class FlowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(vl, "STATE_FILE",
                         str(Path(self.tmp.name) / "voice.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_flow_add_and_list(self):
        r = vl.handle_voice_command(
            "voice flow add booking greet,ask_date,confirm")
        self.assertIn("booking", r)
        r = vl.flows_list()
        self.assertIn("greet", r)
        self.assertIn("ask_date", r)

    def test_flow_add_validation(self):
        self.assertIn("❌", vl.handle_voice_command("voice flow add nosteps"))
        self.assertIn("❌", vl.handle_voice_command("voice flow add name "))

    def test_empty_flows_message(self):
        self.assertIn("Koi dialog flow nahi", vl.flows_list())


class DispatcherTests(unittest.TestCase):
    def test_non_voice_returns_none(self):
        self.assertIsNone(vl.handle_voice_command("aos hire z"))
        self.assertIsNone(vl.handle_voice_command("crew create x"))

    def test_unknown_subcommand(self):
        r = vl.handle_voice_command("voice bogus")
        self.assertIn("voice commands", r)

    def test_agent_requires_arg(self):
        r = vl.handle_voice_command("voice agent")
        self.assertIn("voice agent start", r)


if __name__ == "__main__":
    unittest.main()
