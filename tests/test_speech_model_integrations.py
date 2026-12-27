import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from brain import faster_whisper_integration as faster
from brain import whisper_integration as whisper


class WhisperIntegrationTests(unittest.TestCase):
    def test_transcribe_returns_real_model_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            audio = Path(tmp) / "sample.wav"
            audio.write_bytes(b"fixture")
            model = MagicMock()
            model.transcribe.return_value = {
                "language": "en",
                "text": "spoken words",
                "segments": [
                    {"id": 0, "start": 0.0, "end": 1.25, "text": "spoken words"}
                ],
            }
            with (
                patch.object(whisper, "_load_local_model", return_value=model),
                patch.object(whisper, "_load_state", return_value={"transcriptions": []}),
                patch.object(whisper, "_save_state"),
                patch.object(whisper, "_audit"),
            ):
                result = whisper.whisper_transcribe(str(audio))
            self.assertEqual(result["text"], "spoken words")
            self.assertEqual(result["language"], "en")
            self.assertEqual(result["duration"], 1.25)
            self.assertEqual(model.transcribe.call_args.kwargs["task"], "transcribe")

    def test_model_loading_refuses_uncached_weights(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            "os.environ", {"OKTIMAS_WHISPER_MODEL_DIR": tmp}
        ):
            with self.assertRaisesRegex(FileNotFoundError, "not cached"):
                whisper._load_local_model("base")

    def test_missing_audio_is_reported(self):
        with self.assertRaises(FileNotFoundError):
            whisper.whisper_transcribe("missing-audio.wav")


class FasterWhisperIntegrationTests(unittest.TestCase):
    def test_transcribe_returns_actual_segment_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            audio = Path(tmp) / "sample.wav"
            audio.write_bytes(b"fixture")
            model = MagicMock()
            segment = SimpleNamespace(
                start=0.1,
                end=1.5,
                text="real output",
                avg_logprob=-0.2,
                compression_ratio=1.1,
                no_speech_prob=0.01,
            )
            model.transcribe.return_value = (
                iter([segment]),
                SimpleNamespace(language="en", duration=1.5),
            )
            with (
                patch.object(faster, "_load_local_model", return_value=model),
                patch.object(faster, "_load_state", return_value={"transcriptions": []}),
                patch.object(faster, "_save_state"),
                patch.object(faster, "_audit"),
            ):
                result = faster.faster_whisper_transcribe(str(audio))
            self.assertEqual(result["text"], "real output")
            self.assertEqual(result["language"], "en")
            self.assertEqual(result["segments"][0]["start"], 0.1)
            self.assertEqual(model.transcribe.call_args.kwargs["vad_filter"], True)

    def test_benchmark_requires_a_real_audio_file(self):
        with self.assertRaises(FileNotFoundError):
            faster.faster_whisper_benchmark("base", audio_path="missing-audio.wav")


if __name__ == "__main__":
    unittest.main()
