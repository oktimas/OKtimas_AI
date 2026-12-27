import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import unittest
from unittest.mock import Mock, patch

from communication.voice_stream_engine import (
    detect_voice_for_text,
    StreamingVoicePipeline,
    VOICE_URDU,
    VOICE_ENGLISH,
    speak_realtime
)


class VoiceStreamEngineTests(unittest.TestCase):
    def test_detect_voice_identifies_urdu_and_english(self):
        urdu_sample = "salam hassan bhai kaise hain aap"
        english_sample = "Initialize system cluster architecture"
        arabic_script = "السلام علیکم"

        self.assertEqual(detect_voice_for_text(urdu_sample), VOICE_URDU)
        self.assertEqual(detect_voice_for_text(english_sample), VOICE_ENGLISH)
        self.assertEqual(detect_voice_for_text(arabic_script), VOICE_URDU)

    def test_speak_stream_queues_sentences_properly(self):
        pipeline = StreamingVoicePipeline()

        with patch.object(pipeline, "_tts_generate_sync") as mock_tts:
            with patch("subprocess.run") as mock_run:
                pipeline.speak_stream("Pehla jumla. Doosra jumla! Teesri baat?")
                # Wait briefly for workers to process
                pipeline._generator_thread.join(timeout=1.0)
                pipeline.interrupt()
                self.assertFalse(pipeline.is_playing)

    def test_interrupt_halts_speech_and_clears_queue(self):
        pipeline = StreamingVoicePipeline()
        pipeline.text_queue.put("Some long sentence")
        pipeline.text_queue.put("Another sentence")

        pipeline.interrupt()
        self.assertTrue(pipeline.stop_event.is_set())
        self.assertTrue(pipeline.text_queue.empty())
        self.assertTrue(pipeline.audio_queue.empty())

    def test_speak_realtime_entrypoint(self):
        with patch("communication.voice_stream_engine.streaming_voice.speak_stream") as mock_stream:
            res = speak_realtime("Hello world")
            self.assertIn("voice streaming", res)
            mock_stream.assert_called_once_with("Hello world")


if __name__ == "__main__":
    unittest.main()
