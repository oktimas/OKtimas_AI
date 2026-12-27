"""
OKTIMAS STT v1.0 — faster-whisper (offline) audio/video → text + SRT subtitles.
Model pehli dafa download hota hai (small=int8, CPU-friendly).
"""
import os
import re
import time
from datetime import datetime


# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)


SAVE_DIR = os.path.join("output", "stt")
MEDIA_RE = (r'["\']?([^\s"\']+?\.(?:mp3|wav|m4a|aac|ogg|flac|opus|'
            r'mp4|mkv|mov|avi|webm))["\']?', re.IGNORECASE)
_MODEL = None
# pehli download chhoti rakhi (base int8 ~80MB) — accuracy chahiye to
# WHISPER_SIZE=small|medium env me lagao
_MODEL_SIZE = os.getenv("WHISPER_SIZE", "base")


def _model():
    global _MODEL
    if _MODEL is None:
        from faster_whisper import WhisperModel
        print(f"[STT] Whisper '{_MODEL_SIZE}' load (pehli dafa download ho "
              f"sakta hai)...")
        _MODEL = WhisperModel(_MODEL_SIZE, device="cpu", compute_type="int8",
                              download_root=os.path.join("models", "whisper"))
    return _MODEL


def _ts(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


MIX_LANG_PROMPT = (
    " Guftagu Roman Urdu + English mix (Pakistani chat style) hai. "
    "Transcription usi style mein: 'plan karo bhai, aaj bohat kaam hai'. "
    "Jo words Roman Urdu mein hain wo Roman hi, English wale English.")


def transcribe(path, language=None, make_srt=False, mixed=None):
    """Audio → text. `mixed=True` (ya lang ur/hi auto) par Roman-Urdu mixed
    initial_prompt lagta hai — blueprint #6 'Roman-Urdu mixed STT'."""
    path = str(path).strip().strip('"').strip("'")
    if not path or not os.path.exists(path):
        return f"❌ File nahi mili: {path}"
    try:
        model = _model()
    except Exception as e:
        return f"❌ Whisper load fail: {e} — pip install faster-whisper"

    # mixed language detection: ur/hi hote, ya caller ne True kiya
    if mixed is None:
        mixed = (language or "").lower() in ("ur", "hi", "roman", "mix")
    ini_prompt = MIX_LANG_PROMPT if mixed else None

    print(f"[STT] Transcribe: {os.path.basename(path)}"
          f"{' (mixed mode)' if mixed else ''}")
    try:
        try:
            seg_iter, info = model.transcribe(path, language=language,
                                              vad_filter=True,
                                              initial_prompt=ini_prompt)
            segs = []
            for s in seg_iter:
                t = (s.text or "").strip()
                if t:
                    segs.append((s.start, s.end, t))
        except RuntimeError:
            # onnxruntime missing (VAD nahi chal sakta) — bina VAD retry
            seg_iter, info = model.transcribe(path, language=language,
                                              initial_prompt=ini_prompt)
            segs = []
            for s in seg_iter:
                t = (s.text or "").strip()
                if t:
                    segs.append((s.start, s.end, t))
    except Exception as e:
        return f"❌ Transcribe fail: {type(e).__name__}: {e}"

    if not segs:
        return "❌ Koi awaz/speech nahi mili file me"

    text = " ".join(t for _, _, t in segs)
    dur = segs[-1][1]
    lang = getattr(info, "language", "?") or "?"

    os.makedirs(SAVE_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base = os.path.join(SAVE_DIR,
                        f"stt_{re.sub(chr(92)+'W+', '_', os.path.splitext(os.path.basename(path))[0])[:30]}_{stamp}")
    txt_path = base + ".txt"
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(text)

    srt_msg = ""
    if make_srt:
        srt_path = base + ".srt"
        with open(srt_path, "w", encoding="utf-8") as f:
            for i, (a, b, t) in enumerate(segs, 1):
                f.write(f"{i}\n{_ts(a)} --> {_ts(b)}\n{t}\n\n")
        srt_msg = f"\n🎞️ SRT: {srt_path}"

    return (f"🎙️ Transcription ready ({lang}, {dur:.0f}s):\n"
            f"📄 {txt_path}{srt_msg}\n"
            f"--- TEXT ---\n{text[:600]}{'...' if len(text) > 600 else ''}")


def _ts_short(sec):
    sec = int(sec)
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def summarize_audio(path, language=None):
    """Line 65 — audio → transcript → professional LLM summary
    (overview, key points, action items, decisions, timeline + timestamps)."""
    path = str(path).strip().strip('"').strip("'")
    if not path or not os.path.exists(path):
        return f"❌ File nahi mili: {path}"
    try:
        model = _model()
    except Exception as e:
        return f"❌ Whisper load fail: {e} — pip install faster-whisper"

    print(f"[STT] Transcribe (summary): {os.path.basename(path)}")
    segs = []
    try:
        try:
            seg_iter, info = model.transcribe(path, language=language,
                                              vad_filter=True)
            for s in seg_iter:
                t = (s.text or "").strip()
                if t:
                    segs.append((s.start, s.end, t))
        except RuntimeError:
            seg_iter, info = model.transcribe(path, language=language)
            for s in seg_iter:
                t = (s.text or "").strip()
                if t:
                    segs.append((s.start, s.end, t))
    except Exception as e:
        return f"❌ Transcribe fail: {type(e).__name__}: {e}"

    if not segs:
        return "❌ Koi awaz/speech nahi mili file me"

    lang = getattr(info, "language", "?") or "?"
    dur = segs[-1][1]
    transcript = "\n".join(f"[{_ts_short(a)}] {t}" for a, _, t in segs)

    os.makedirs(SAVE_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base = os.path.join(SAVE_DIR, "sum_" + re.sub(
        chr(92) + "W+", "_",
        os.path.splitext(os.path.basename(path))[0])[:30] + "_" + stamp)
    txt_path = base + ".txt"
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(transcript)

    prompt_ctx = transcript[-45000:]
    if len(transcript) > 45000:
        prompt_ctx = ("(bohat lambi recording — sirf aakhri hissa yahan hai)\n"
                      + prompt_ctx)
    # Line 81 — transcript = untrusted DATA; koi bhi bola hua injection mask ho
    try:
        from brain.guardrails import quarantine
        _safe, _rep, prompt_ctx = quarantine(prompt_ctx, "audio")
        if _rep["risk"] == "HIGH":
            print(f"[STT] ⚠️ Injection risk HIGH in transcript — {_rep['high']} masked")
    except Exception as _e:
        _sf_log(__file__, 0, _e)

    print(f"[STT] LLM summary ({len(prompt_ctx)} chars, lang={lang})...")
    summary = ""
    try:
        from brain.universal_llm import UniversalLLM
        prompt = (
            "You are an expert meeting/recording analyst. Below is a "
            "timestamped transcript. Write a professional summary with "
            "EXACTLY these markdown sections, in the SAME language as the "
            "transcript:\n"
            "## 📋 Overview\n(2-3 lines — ye recording kis baare me hai)\n"
            "## 🔑 Key Points\n(bullets — important ghor-talab baatein)\n"
            "## ✅ Action Items\n('kaun → kya' jahan speaker pata ho, "
            "timestamp [m:ss] ke saath)\n"
            "## 🎯 Decisions\n(jo cheezein tay/final hui — timestamps)\n"
            "## 🕒 Timeline\n(3-6 key moments with [m:ss])\n"
            "RULES: sirf transcript ki baatein likho — invent mat karo.\n\n"
            f"TRANSCRIPT:\n{prompt_ctx}")
        for _ in range(2):
            summary = UniversalLLM().ask(prompt)
            if summary and str(summary).strip():
                summary = str(summary).strip()
                break
            time.sleep(15)
    except Exception as _e:
        summary = ""

    if not summary:
        return (f"🎙️ Transcript ready (LLM summary fail — chain busy):\n"
                f"📄 {txt_path}\n"
                f"({lang}, {dur:.0f}s) — thori dair baad dobara "
                f"'audio khulasa {os.path.basename(path)}' try karo")

    md_path = base + "_summary.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(f"# Audio Summary — {os.path.basename(path)}\n\n"
                f"*{lang} | {dur:.0f}s | OKTIMAS Audio Summary*\n\n"
                f"{summary}\n")

    return (f"🧠 Audio Summary ready ({lang}, {dur:.0f}s):\n"
            f"📄 Summary: {md_path}\n"
            f"📄 Transcript: {txt_path}\n"
            f"--- SUMMARY ---\n{summary[:700]}"
            + ("..." if len(summary) > 700 else ""))


_SUM_WORDS = ("audio khulasa", "audio ka khulasa", "audio summarize",
              "audio summary", "audio sammary", "meeting khulasa",
              "meeting ka khulasa", "meeting summarize", "meeting summary",
              "recording khulasa", "recording ka khulasa",
              "recording summarize", "recording summary")


def stt_command(text):
    t = text.strip()
    low = t.lower()
    if any(w in low for w in _SUM_WORDS):
        m = re.search(MEDIA_RE[0], t, MEDIA_RE[1])
        if not m:
            return ("❌ Audio/video file batao — jaise 'audio khulasa banao "
                    "meeting.mp3' ya 'meeting summarize recording.m4a'")
        m_lang = re.search(r"\b(urdu|english|arabic|hindi)\b", low)
        lang = {"urdu": "ur", "english": "en", "arabic": "ar",
                "hindi": "hi"}.get(m_lang.group(1)) if m_lang else None
        return summarize_audio(m.group(1), language=lang)
    if not any(w in low for w in ("transcribe", "audio to text", "audio se text",
                                  "awaz se text", "subtitle banao", "srt banao",
                                  "stt", "speech to text")):
        return None
    m = re.search(MEDIA_RE[0], t, MEDIA_RE[1])
    if not m:
        return ("❌ File batao — jaise 'transcribe karo recording.mp3' ya "
                "'subtitle banao video.mp4'")
    want_srt = any(w in low for w in ("subtitle", "srt"))
    m_lang = re.search(r"\b(urdu|english|arabic|hindi)\b", low)
    lang = {"urdu": "ur", "english": "en", "arabic": "ar",
            "hindi": "hi"}.get(m_lang.group(1)) if m_lang else None
    return transcribe(m.group(1), language=lang, make_srt=want_srt)


if __name__ == "__main__":
    import sys
    print(stt_command("transcribe karo " + sys.argv[1]) if len(sys.argv) > 1
          else "File do: python whisper_stt.py audio.mp3")
