"""Wave-9T tests — verify the 101 translation/speech/i18n repos are sealed in state."""
import json, os, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "data", "batch222_state.json")


class Wave9TTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.state = json.load(open(STATE, encoding="utf-8"))
        cls.done = cls.state.get("done", {})

    def test_all_101_slugs_present(self):
        slugs = ["translation-agent", "indictrans2", "fairseq-nllb",
                 "seamless-communication", "opus-mt", "libretranslate",
                 "argos-translate", "opennmt-py", "ctranslate2", "marian",
                 "bilingual-book-maker", "deepl-python", "transformers",
                 "sentencepiece", "comet", "sacrebleu", "mt-metrics-eval",
                 "flores", "whisper", "faster-whisper", "whisper-cpp",
                 "whisperlive", "whisper-streaming", "vosk-api", "speechbrain",
                 "espnet", "kaldi", "pyannote-audio", "indicwhisper",
                 "tts-coqui", "piper", "bark", "openvoice", "espeak-ng",
                 "indic-tts", "pipecat", "livekit-agents", "streamspeech",
                 "lingo-dev", "weblate", "pontoon", "tolgee-platform",
                 "translate-toolkit", "cldr", "icu", "message-format-wg",
                 "fluent", "babel", "formatjs", "i18next", "react-i18next",
                 "js-lingui", "vue-i18n", "ruby-i18n", "crowdin-cli",
                 "videolingo", "krillin-ai", "pyvideotrans", "subsai",
                 "whisperx", "stable-ts", "whisper-timestamped", "ffsubsync",
                 "subtitleedit", "aegisub", "srt", "pysrt", "aeneas",
                 "montreal-forced-aligner", "gentle", "ffmpeg", "ffmpeg-python",
                 "yt-dlp", "anki", "fsrs4anki", "py-fsrs", "awesome-fsrs",
                 "halflife-regression", "languagetool", "language-tool-python",
                 "phonemizer", "common-voice", "speech-recognition", "spacy",
                 "stanza", "nltk", "urduhack", "indic-nlp-library", "indicxlit",
                 "indicbert", "indicnlp-catalog", "camel-tools", "arabert",
                 "langchain", "langgraph", "autogen", "crewai", "llama-index",
                 "ollama", "llama-cpp", "vllm"]
        missing = [s for s in slugs if s not in self.done]
        self.assertEqual(missing, [], f"missing: {missing}")

    def test_state_structure(self):
        self.assertIn("done", self.state)
        self.assertIn("log", self.state)


if __name__ == "__main__":
    unittest.main()
