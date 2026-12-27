"""Optional Whisper SDK availability and failure reporting tests."""
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import faster_whisper_integration as faster
from brain import whisper_integration as whisper


class WhisperAdapterTests(unittest.TestCase):
    def test_whisper_import_error_is_discoverable_and_actionable(self):
        error = "OSError: native runtime unavailable"
        with patch.object(whisper, "_whisper", None), patch.object(
            whisper, "_WHISPER_IMPORT_ERROR", error
        ):
            info = whisper.whisper_get_info()
            self.assertFalse(info["available"])
            self.assertEqual(info["load_error"], error)
            with self.assertRaisesRegex(RuntimeError, "native runtime unavailable"):
                whisper._load_local_model("base")

    def test_faster_whisper_import_error_is_discoverable_and_actionable(self):
        error = "OSError: ctranslate2 runtime unavailable"
        with patch.object(faster, "_WhisperModel", None), patch.object(
            faster, "_FASTER_WHISPER_IMPORT_ERROR", error
        ):
            info = faster.faster_whisper_get_info()
            self.assertFalse(info["available"])
            self.assertEqual(info["load_error"], error)
            with self.assertRaisesRegex(RuntimeError, "ctranslate2 runtime unavailable"):
                faster._load_local_model("base", "int8")


if __name__ == "__main__":
    unittest.main()
