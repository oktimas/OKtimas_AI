# -*- coding: utf-8 -*-
"""Wave 9T — 101 translation/speech/i18n/education repos into batch222 state.

Usage:
    py tools/wave9t_add.py            # add all, skip already-done
"""
from __future__ import annotations

import json, sys, os
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "data", "batch222_state.json")

# (slug, style, note) — style per settled decisions:
#   kit = new kit module adapter | already = open_or_ignored (pre-sealed)
#   heavy-defer = heavy binary | os-only = not pip-installable
REPOS = [
    ("translation-agent", "kit", "tools/translation_kit.py"),
    ("indictrans2", "heavy-defer", "AI4Bharat MT"),
    ("fairseq-nllb", "heavy-defer", "fairseq nllb branch"),
    ("seamless-communication", "heavy-defer", "Meta seamless"),
    ("opus-mt", "heavy-defer", "Helsinki-NLP"),
    ("libretranslate", "kit", "translation_kit"),
    ("argos-translate", "kit", "translation_kit"),
    ("opennmt-py", "kit", "translation_kit"),
    ("ctranslate2", "kit", "translation_kit"),
    ("marian", "heavy-defer", "marian-nmt C++"),
    ("bilingual-book-maker", "kit", "translation_kit"),
    ("deepl-python", "kit", "translation_kit"),
    ("transformers", "kit", "translation_kit"),
    ("sentencepiece", "kit", "translation_kit"),
    ("comet", "kit", "translation_kit"),
    ("sacrebleu", "kit", "translation_kit"),
    ("mt-metrics-eval", "heavy-defer", "google-research"),
    ("flores", "heavy-defer", "facebookresearch"),
    ("whisper", "kit", "speech_asr_kit"),
    ("faster-whisper", "kit", "speech_asr_kit"),
    ("whisper-cpp", "heavy-defer", "C++ binary"),
    ("whisperlive", "kit", "speech_asr_kit"),
    ("whisper-streaming", "heavy-defer", "ufal streaming"),
    ("vosk-api", "kit", "speech_asr_kit"),
    ("speechbrain", "kit", "speech_asr_kit"),
    ("espnet", "heavy-defer", "heavy"),
    ("kaldi", "heavy-defer", "C++ heavy"),
    ("pyannote-audio", "kit", "speech_asr_kit"),
    ("indicwhisper", "heavy-defer", "AI4Bharat"),
    ("tts-coqui", "kit", "subtitle_kit"),
    ("piper", "heavy-defer", "rhasspy binary"),
    ("bark", "kit", "subtitle_kit"),
    ("openvoice", "kit", "subtitle_kit"),
    ("espeak-ng", "os-only", "system binary"),
    ("indic-tts", "heavy-defer", "AI4Bharat"),
    ("pipecat", "kit", "subtitle_kit"),
    ("livekit-agents", "kit", "subtitle_kit"),
    ("streamspeech", "kit", "subtitle_kit"),
    ("lingo-dev", "kit", "i18n_kit"),
    ("weblate", "heavy-defer", "Django app"),
    ("pontoon", "heavy-defer", "Mozilla Django"),
    ("tolgee-platform", "heavy-defer", "Java/Kotlin"),
    ("translate-toolkit", "kit", "i18n_kit"),
    ("cldr", "heavy-defer", "unicode-org data"),
    ("icu", "heavy-defer", "unicode-org C/C++"),
    ("message-format-wg", "heavy-defer", "spec WG"),
    ("fluent", "kit", "i18n_kit"),
    ("babel", "kit", "i18n_kit"),
    ("formatjs", "kit", "i18n_kit"),
    ("i18next", "kit", "i18n_kit"),
    ("react-i18next", "kit", "i18n_kit"),
    ("js-lingui", "kit", "i18n_kit"),
    ("vue-i18n", "kit", "i18n_kit"),
    ("ruby-i18n", "kit", "i18n_kit"),
    ("crowdin-cli", "heavy-defer", "Java CLI"),
    ("videolingo", "heavy-defer", "subtitle app"),
    ("krillin-ai", "heavy-defer", "Go binary"),
    ("pyvideotrans", "kit", "subtitle_kit"),
    ("subsai", "kit", "subtitle_kit"),
    ("whisperx", "kit", "speech_asr_kit"),
    ("stable-ts", "kit", "subtitle_kit"),
    ("whisper-timestamped", "kit", "subtitle_kit"),
    ("ffsubsync", "kit", "subtitle_kit"),
    ("subtitleedit", "os-only", "Windows app"),
    ("aegisub", "os-only", "desktop app"),
    ("srt", "kit", "subtitle_kit"),
    ("pysrt", "kit", "subtitle_kit"),
    ("aeneas", "kit", "subtitle_kit"),
    ("montreal-forced-aligner", "kit", "subtitle_kit"),
    ("gentle", "kit", "subtitle_kit"),
    ("ffmpeg", "heavy-defer", "C binary"),
    ("ffmpeg-python", "kit", "subtitle_kit"),
    ("yt-dlp", "kit", "subtitle_kit"),
    ("anki", "house", "desktop app / ref"),
    ("fsrs4anki", "kit", "subtitle_kit"),
    ("py-fsrs", "kit", "subtitle_kit"),
    ("awesome-fsrs", "ref", "awesome list"),
    ("halflife-regression", "kit", "subtitle_kit"),
    ("languagetool", "kit", "i18n_kit"),
    ("language-tool-python", "kit", "i18n_kit"),
    ("phonemizer", "kit", "speech_asr_kit"),
    ("common-voice", "ref", "dataset project"),
    ("speech-recognition", "kit", "speech_asr_kit"),
    ("spacy", "kit", "translation_kit"),
    ("stanza", "kit", "translation_kit"),
    ("nltk", "kit", "translation_kit"),
    ("urduhack", "kit", "translation_kit"),
    ("indic-nlp-library", "kit", "translation_kit"),
    ("indicxlit", "kit", "translation_kit"),
    ("indicbert", "heavy-defer", "AI4Bharat model"),
    ("indicnlp-catalog", "ref", "catalog list"),
    ("camel-tools", "kit", "translation_kit"),
    ("arabert", "heavy-defer", "aub-mind model"),
    # already-sealed (open_or_ignored) per settled decision
    ("langchain", "already", "sealed earlier"),
    ("langgraph", "already", "sealed earlier"),
    ("autogen", "already", "sealed earlier"),
    ("crewai", "already", "sealed earlier"),
    ("llama-index", "already", "sealed earlier"),
    ("ollama", "already", "sealed earlier"),
    ("llama-cpp", "already", "sealed earlier"),
    ("vllm", "already", "sealed earlier"),
]

SKIP_KEYS = {"langchain", "langgraph", "autogen", "crewai",
             "llama-index", "ollama", "llama-cpp", "vllm"}

def main() -> None:
    s = json.load(open(STATE, encoding="utf-8"))
    done = s.setdefault("done", {})
    log = s.setdefault("log", [])
    added = skipped = 0
    for slug, style, note in REPOS:
        if slug in SKIP_KEYS:
            # mark open_or_ignored style entry, keep count
            done[slug] = "open_or_ignored"
            log.append(f"[9T] {slug}: already sealed — skipped")
            skipped += 1
            continue
        entry = {"style": style, "module": note,
                 "ts": datetime.now().isoformat(), "wave": "9T"}
        done[slug] = entry
        log.append(f"[9T] {slug}: added style={style} ({note})")
        added += 1
    json.dump(s, open(STATE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"WAVE-9T-ADDED: {added} | skipped(sealed): {skipped} | total now: {len(done)}")

if __name__ == "__main__":
    main()
