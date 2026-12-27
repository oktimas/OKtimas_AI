"""
OKTIMAS VOICE ENGINE v2.0 — Natural Neural Voice
Primary: Microsoft Edge-TTS (neural, free, unlimited — Urdu + English native voices)
Fallback: gTTS (robotic but reliable)

Same `generate_tts_free()` signature — ai_engine.py ke saath drop-in compatible.
"""
import os
import re
import asyncio

_URDU_RE = re.compile(r"[\u0600-\u06FF]")

# Curated world-class voices (natural + professional)
VOICES = {
    "ur_male": "ur-PK-AsadNeural",
    "ur_female": "ur-PK-UzmaNeural",
    "en_male_deep": "en-US-ChristopherNeural",
    "en_male_friendly": "en-US-GuyNeural",
    "en_female": "en-US-AriaNeural",
    "en_female_warm": "en-US-JennyNeural",
    "en_gb_male": "en-GB-RyanNeural",
    "ar_male": "ar-SA-HamedNeural",
    "hi_male": "hi-IN-MadhurNeural",
}

DEFAULT_EN = VOICES["en_male_deep"]
DEFAULT_UR = VOICES["ur_male"]


def _detect_voice(text, voice=None):
    if voice:
        return VOICES.get(voice, voice)
    if _URDU_RE.search(text):
        return DEFAULT_UR
    return DEFAULT_EN


def _edge_tts(text, output_file, voice, rate=None, pitch=None):
    import edge_tts

    async def _run():
        comm = edge_tts.Communicate(text, voice)
        if rate or pitch:
            comm.rate = rate or "+0%"
            comm.pitch = pitch or "+0Hz"
        await comm.save(output_file)

    asyncio.run(_run())
    return os.path.exists(output_file) and os.path.getsize(output_file) > 0


def generate_voice(text, output_file="output.mp3", voice=None,
                   rate=None, pitch=None):
    """Natural neural voice — Urdu/English auto-detect, gTTS fallback."""
    text = str(text).strip()
    if not text:
        return False
    v = _detect_voice(text, voice)
    try:
        ok = _edge_tts(text, output_file, v, rate, pitch)
        if ok:
            print(f"[Voice] Edge-TTS OK — {v} -> {output_file}")
            return True
    except Exception as e:
        print(f"[Voice] Edge-TTS fail ({str(e)[:80]}) — gTTS fallback...")
    # Fallback: gTTS
    try:
        from gtts import gTTS
        lang = "ur" if _URDU_RE.search(text) else "en"
        gTTS(text=text, lang=lang, slow=False).save(output_file)
        return os.path.exists(output_file) and os.path.getsize(output_file) > 0
    except Exception as e:
        print(f"[Voice] gTTS bhi fail: {e}")
        return False


def generate_tts_free(text, output_file="output.mp3"):
    """Backward-compatible wrapper — ab neural voice deta hai."""
    return generate_voice(text, output_file)


def list_voices():
    return "\n".join(f"  {k}: {v}" for k, v in VOICES.items())
