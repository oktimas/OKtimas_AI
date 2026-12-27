"""
OKtimas Quran API - Authentic Quran Data
Source: api.alquran.cloud (Free, verified)
"""
import os
import json
import requests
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
    _sf_logger.warning("failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)



class QuranAPI:
    CACHE_DIR = "brain/quran_cache"

    # Surah name to number mapping
    SURAH_MAP = {
        "fatiha": 1, "fatihah": 1, "alfatiha": 1, "al-fatiha": 1,
        "baqarah": 2, "baqara": 2, "al-baqarah": 2,
        "imran": 3, "al-imran": 3,
        "nisa": 4, "al-nisa": 4,
        "maidah": 5, "al-maidah": 5,
        "anam": 6, "al-anam": 6,
        "araf": 7, "al-araf": 7,
        "anfal": 8, "al-anfal": 8,
        "tawbah": 9, "at-tawbah": 9,
        "yunus": 10, "younus": 10,
        "hud": 11,
        "yusuf": 12, "yousuf": 12,
        "rad": 13, "ar-rad": 13,
        "ibrahim": 14,
        "hijr": 15, "al-hijr": 15,
        "nahl": 16, "an-nahl": 16,
        "isra": 17, "al-isra": 17,
        "kahf": 18, "al-kahf": 18,
        "maryam": 19,
        "taha": 20,
        "anbiya": 21, "al-anbiya": 21,
        "hajj": 22, "al-hajj": 22,
        "muminun": 23,
        "nur": 24, "an-nur": 24,
        "furqan": 25, "al-furqan": 25,
        "shuara": 26,
        "naml": 27, "an-naml": 27,
        "qasas": 28, "al-qasas": 28,
        "ankabut": 29,
        "rum": 30, "ar-rum": 30,
        "luqman": 31,
        "sajdah": 32, "as-sajdah": 32,
        "ahzab": 33, "al-ahzab": 33,
        "saba": 34,
        "fatir": 35,
        "yaseen": 36, "yasin": 36, "ya-seen": 36,
        "saffat": 37, "as-saffat": 37,
        "sad": 38,
        "zumar": 39, "az-zumar": 39,
        "ghafir": 40,
        "fussilat": 41,
        "shura": 42, "ash-shura": 42,
        "zukhruf": 43, "az-zukhruf": 43,
        "dukhan": 44, "ad-dukhan": 44,
        "jathiyah": 45,
        "ahqaf": 46, "al-ahqaf": 46,
        "muhammad": 47,
        "fath": 48, "al-fath": 48,
        "hujurat": 49, "al-hujurat": 49,
        "qaf": 50,
        "dhariyat": 51, "adh-dhariyat": 51,
        "tur": 52, "at-tur": 52,
        "najm": 53, "an-najm": 53,
        "qamar": 54, "al-qamar": 54,
        "rahman": 55, "ar-rahman": 55,
        "waqiah": 56, "al-waqiah": 56,
        "hadid": 57, "al-hadid": 57,
        "mujadilah": 58,
        "hashr": 59, "al-hashr": 59,
        "mumtahanah": 60,
        "saff": 61, "as-saff": 61,
        "jumuah": 62, "al-jumuah": 62,
        "munafiqun": 63,
        "taghabun": 64,
        "talaq": 65, "at-talaq": 65,
        "tahrim": 66, "at-tahrim": 66,
        "mulk": 67, "al-mulk": 67,
        "qalam": 68, "al-qalam": 68,
        "haqqah": 69, "al-haqqah": 69,
        "maarij": 70,
        "nuh": 71,
        "jinn": 72, "al-jinn": 72,
        "muzzammil": 73,
        "muddaththir": 74,
        "qiyamah": 75, "al-qiyamah": 75,
        "insan": 76, "al-insan": 76,
        "mursalat": 77, "al-mursalat": 77,
        "naba": 78, "an-naba": 78,
        "naziat": 79, "an-naziat": 79,
        "abasa": 80,
        "takwir": 81, "at-takwir": 81,
        "infitar": 82, "al-infitar": 82,
        "mutaffifin": 83,
        "inshiqaq": 84, "al-inshiqaq": 84,
        "buruj": 85, "al-buruj": 85,
        "tariq": 86, "at-tariq": 86,
        "ala": 87, "al-ala": 87,
        "ghashiyah": 88,
        "fajr": 89, "al-fajr": 89,
        "balad": 90, "al-balad": 90,
        "shams": 91, "ash-shams": 91,
        "layl": 92, "al-layl": 92,
        "duha": 93, "ad-duha": 93,
        "sharh": 94, "ash-sharh": 94,
        "tin": 95, "at-tin": 95,
        "alaq": 96, "al-alaq": 96,
        "qadr": 97, "al-qadr": 97,
        "bayyinah": 98, "al-bayyinah": 98,
        "zalzalah": 99, "az-zalzalah": 99,
        "adiyat": 100, "al-adiyat": 100,
        "qariah": 101, "al-qariah": 101,
        "takathur": 102, "at-takathur": 102,
        "asr": 103, "al-asr": 103,
        "humazah": 104, "al-humazah": 104,
        "fil": 105, "al-fil": 105,
        "quraysh": 106,
        "maun": 107, "al-maun": 107,
        "kawthar": 108, "al-kawthar": 108,
        "kafirun": 109, "al-kafirun": 109,
        "nasr": 110, "an-nasr": 110,
        "lahab": 111, "al-lahab": 111,
        "ikhlas": 112, "al-ikhlas": 112,
        "falaq": 113, "al-falaq": 113,
        "nas": 114, "an-nas": 114, "naas": 114,
    }

    def __init__(self):
        os.makedirs(self.CACHE_DIR, exist_ok=True)

    def get_surah_number(self, name):
        """Surah name ko number mein convert karein."""
        if not name:
            return None
        clean = name.lower().strip()
        # Remove "surah", "surat", "al-", "ar-", "as-"
        clean = clean.replace("surah", "").replace("surat", "").strip()
        clean = clean.replace("al-", "").replace("ar-", "").replace("as-", "").replace("at-", "").replace("an-", "").replace("az-", "").replace("ad-", "").replace("ash-", "").replace("adh-", "").strip()
        clean = clean.replace("-", "").replace(" ", "")

        # Direct match
        if clean in self.SURAH_MAP:
            return self.SURAH_MAP[clean]

        # Try with common variations
        for key, num in self.SURAH_MAP.items():
            if clean in key or key in clean:
                return num

        # Try numeric
        try:
            n = int(clean)
            if 1 <= n <= 114:
                return n
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 159, _e)
            pass

        return None

    def get_surah_translation(self, surah_name, start=1, end=None):
        """
        Surah ka tarjuma lein — asli, verified, quran.com se.
        Returns formatted string.
        """
        surah_num = self.get_surah_number(surah_name)
        if not surah_num:
            return f"Surah '{surah_name}' nahi mili. Sahi naam likhein."

        # Cache check
        cache_file = os.path.join(self.CACHE_DIR, f"surah_{surah_num}_urdu.json")
        data = None

        if os.path.exists(cache_file):
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 181, _e)
                pass

        # Fetch from API if not cached
        if not data:
            try:
                # Use alquran.cloud API — authentic
                url = f"http://api.alquran.cloud/v1/surah/{surah_num}/ur.jalandhry"
                res = requests.get(url, timeout=10)
                if res.status_code == 200:
                    result = res.json()
                    if result.get("code") == 200:
                        data = result["data"]
                        # Cache it
                        with open(cache_file, "w", encoding="utf-8") as f:
                            json.dump(data, f, ensure_ascii=False, indent=2)
            except Exception as e:
                return f"API error: {e}"

        if not data:
            return f"Surah {surah_num} ka data nahi mila."

        # Get Arabic too
        arabic_cache = os.path.join(self.CACHE_DIR, f"surah_{surah_num}_arabic.json")
        arabic_data = None
        if os.path.exists(arabic_cache):
            try:
                with open(arabic_cache, "r", encoding="utf-8") as f:
                    arabic_data = json.load(f)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 210, _e)
                pass

        if not arabic_data:
            try:
                url = f"http://api.alquran.cloud/v1/surah/{surah_num}"
                res = requests.get(url, timeout=10)
                if res.status_code == 200:
                    arabic_data = res.json()["data"]
                    with open(arabic_cache, "w", encoding="utf-8") as f:
                        json.dump(arabic_data, f, ensure_ascii=False, indent=2)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 221, _e)
                pass

        # Build response
        surah_name_en = data.get("englishName", "")
        surah_name_ar = data.get("name", "")
        total_ayahs = data.get("numberOfAyahs", 0)

        ayahs = data.get("ayahs", [])
        arabic_ayahs = arabic_data.get("ayahs", []) if arabic_data else []

        if end is None:
            end = total_ayahs
        start = max(1, start)
        end = min(end, total_ayahs)

        lines = [f"📖 Surah {surah_name_en} ({surah_name_ar}) — Ayah {start}-{end}"]
        lines.append("─" * 50)

        for i in range(start - 1, end):
            if i >= len(ayahs):
                break
            ayah_num = ayahs[i].get("numberInSurah", i + 1)
            urdu = ayahs[i].get("text", "")
            arabic = arabic_ayahs[i].get("text", "") if i < len(arabic_ayahs) else ""

            lines.append(f"\n{ayah_num}. {arabic}")
            lines.append(f"   {urdu}")

        lines.append("\n" + "─" * 50)
        lines.append(f"Source: AlQuran.cloud (Jalandhry Urdu)")

        return "\n".join(lines)

    def get_ayah(self, surah_name, ayah_num):
        """Ek ayah lein."""
        return self.get_surah_translation(surah_name, ayah_num, ayah_num)


# Global instance
quran_api = QuranAPI()