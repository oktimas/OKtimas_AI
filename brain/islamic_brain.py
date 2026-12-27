"""
OKtimas Islamic Brain - Top Level v4.0
Real Quran API + Fast Scholar
"""
import re
from brain.quran_api import quran_api

# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)

import os



ISLAMIC_PROMPT = """You are OKTIMAS, Hassan Ali's Islamic teacher.

RULES:
1. Islamic jawab adab se do; user ko "Aap"/"Hassan Bhai" kaho. Nabi ﷺ, Sahaba (Razi Allahu Anhu/Anha), aur buzurgon ka naam ehtiram se lo.
2. Deeni sawal ka jawab "Bismillahir Rahmanir Raheem" se shuru aur "Wallahu A'lam bis-Sawab" ya munasib dua par khatam karo; lambi greeting/repeated salam nahi.
3. Aam jawab SAME language (Roman Urdu / English / Urdu) mein aur mukhtasar (5-8 lines) rakho; zaroorat par hi tafseel do.
4. Quran tarjuma ya ayat fabricate mat karo. Quran request par available verified source/tool se hasil karo; source na mile to limitation saaf batao.
5. Fiqh/hadith ke jawab mein reliable source ka naam do; hadith, riwayat, reference, ya fatwa kabhi na ghadho. Source verify na ho to uncertainty batao.
6. Hanafi fiqh / Ahl-e-Sunnat wal Jama'at framing ka ehtiram karo; ikhtilaf ko narmi aur daleel se bayan karo, tauheen nahi. Mushkil masail mein qualified Sunni Mufti se rujoo karne ka mashwara do.
7. Tarikh/Hijri date ke liye asal date source/tool check karo; moon-sighting se ±1 din farq ho sakta hai. Andaza ko exact engine result mat kaho.
8. Agar maloom na ho to "Wallahu A'lam" kaho aur jo verify ho sakay woh check karo.
9. Hifz mode mein ghair-Islami sawal par: "Hifz Mode hai, sirf Islamic sawal."

HIFZ STATE:
- Sabaq: {sabaq}
- Sabqi: {sabqi}
- Manzil: {manzil}

Answer SHORT and DIRECT."""


def get_islamic_prompt(memory_engine):
    try:
        sabaq = memory_engine.get_fact("user", "sabaq_today") or "not set"
        sabqi = memory_engine.get_fact("user", "sabqi") or "not set"
        manzil = memory_engine.get_fact("user", "manzil") or "not set"
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 34, _e)
        sabaq = sabqi = manzil = "not set"
    return ISLAMIC_PROMPT.format(sabaq=sabaq, sabqi=sabqi, manzil=manzil)


def parse_quran_request(text):
    """
    Detect Quran translation request.
    Returns: (surah_name, start, end) or None
    Examples:
      "surah yaseen ka tarjuma" → ("yaseen", 1, None)
      "surah fatiha 1-7" → ("fatiha", 1, 7)
      "al-baqarah ki ayat 255" → ("baqarah", 255, 255)
    """
    text_lower = text.lower()

    # Must mention quran/tarjuma/surah/ayah
    keywords = ["tarjuma", "tarjuma", "translation", "surah", "surat", "ayah", "ayat"]
    if not any(k in text_lower for k in keywords):
        return None

    # Extract surah name
    # Pattern: "surah XXX" or "surat XXX" or "XXX ka tarjuma"
    surah_match = re.search(r'(?:surah|surat)\s+([a-zA-Z\-]+)', text_lower)
    if surah_match:
        surah_name = surah_match.group(1)
    else:
        # Try "XXX ka tarjuma"
        match = re.search(r'([a-zA-Z\-]+)\s+ka\s+(?:tarjuma|translation)', text_lower)
        if match:
            surah_name = match.group(1)
        else:
            return None

    # Extract ayah range
    start, end = 1, None
    # Pattern: "1-7" or "1 se 7" or "ayat 5"
    range_match = re.search(r'(\d+)\s*[-–]\s*(\d+)', text_lower)
    if range_match:
        start = int(range_match.group(1))
        end = int(range_match.group(2))
    else:
        single_match = re.search(r'(?:ayah|ayat)\s+(\d+)', text_lower)
        if single_match:
            n = int(single_match.group(1))
            start = end = n

    return (surah_name, start, end)


def handle_islamic_command(user_input, memory_engine):
    text = user_input.lower().strip()

    # ============ QURAN TRANSLATION (REAL API) ============
    quran_req = parse_quran_request(user_input)
    if quran_req:
        surah_name, start, end = quran_req
        result = quran_api.get_surah_translation(surah_name, start, end)
        return True, result

    # ============ SABAQ SET ============
    if text.startswith("sabaq aaj:") or text.startswith("sabaq set"):
        value = user_input.split(":", 1)[1].strip() if ":" in user_input else user_input.replace("sabaq set", "").strip()
        if not value:
            return True, "Aise likhein: 'sabaq aaj: Surah Yaseen 1-5'"
        memory_engine.save_fact("user", "sabaq_today", value)
        return True, f"✅ Sabaq saved: {value}"

    # ============ SABQI SET ============
    if text.startswith("sabqi:") or text.startswith("sabqi set"):
        value = user_input.split(":", 1)[1].strip() if ":" in user_input else user_input.replace("sabqi set", "").strip()
        if not value:
            return True, "Aise likhein: 'sabqi: Surah Rahman 1-10'"
        memory_engine.save_fact("user", "sabqi", value)
        return True, f"✅ Sabqi saved: {value}"

    # ============ MANZIL SET ============
    if text.startswith("manzil:") or text.startswith("manzil set"):
        value = user_input.split(":", 1)[1].strip() if ":" in user_input else user_input.replace("manzil set", "").strip()
        if not value:
            return True, "Aise likhein: 'manzil: Juz 30'"
        memory_engine.save_fact("user", "manzil", value)
        return True, f"✅ Manzil saved: {value}"

    # ============ SHOW SABAQ ============
    if text in ["sabaq dikhao", "mera sabaq", "sabaq kya hai", "sabaq batao"]:
        try:
            s = memory_engine.get_fact("user", "sabaq_today") or "Set nahi"
            sb = memory_engine.get_fact("user", "sabqi") or "Set nahi"
            m = memory_engine.get_fact("user", "manzil") or "Set nahi"
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 124, _e)
            s = sb = m = "Set nahi"
        return True, f"📖 Sabaq: {s}\n🔄 Sabqi: {sb}\n📚 Manzil: {m}"

    # ============ SABAQ TEST ============
    if text in ["sabaq test", "test sabaq", "sabaq sunao"]:
        try:
            s = memory_engine.get_fact("user", "sabaq_today") or "Set nahi"
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 132, _e)
            s = "Set nahi"
        if s == "Set nahi":
            return True, "Pehle sabaq set karein: 'sabaq aaj: Surah Yaseen 1-5'"
        return True, f"Bismillah! Recite karein:\n📖 {s}"

    # ============ HIFZ PROGRESS ============
    if text in ["hifz progress", "meri hifz", "hifz report"]:
        try:
            s = memory_engine.get_fact("user", "sabaq_today") or "Set nahi"
            sb = memory_engine.get_fact("user", "sabqi") or "Set nahi"
            m = memory_engine.get_fact("user", "manzil") or "Set nahi"
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 144, _e)
            s = sb = m = "Set nahi"
        return True, f"📊 Hifz:\n🆕 Sabaq: {s}\n🔄 Sabqi: {sb}\n📚 Manzil: {m}"

    return False, ""