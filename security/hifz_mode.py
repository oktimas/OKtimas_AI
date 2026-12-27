"""
OKtimas Hifz Mode - Top Level v3.0
Namaz times + Islamic filter + Emergency + Progress
"""
import os
import json
import requests
from datetime import datetime, timedelta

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


ISLAMIC_KEYWORDS = [
    "dua", "namaz", "salah", "salaat", "quran", "qur'an", "surah", "sura",
    "ayat", "ayah", "tajweed", "tajwid", "wudu", "wuzu", "ghusal", "ghusl",
    "hifz", "sabaq", "sabqi", "manzil", "tilawat", "recite", "recitation",
    "prayer", "masjid", "mosque", "islam", "islamic", "allah", "muhammad",
    "nabi", "prophet", "hadith", "sunnah", "ramadan", "roza", "fasting",
    "zakat", "hajj", "umrah", "kalma", "shahada", "iman", "zikr", "dhikr",
    "bathroom", "washroom", "toilet", "sote", "uthne", "safar", "travel",
    "bimari", "sick", "iftar", "sehri", "sawab", "gunah", "jannat", "jahannam",
    "farz", "sunnat", "wajib", "nafl", "tahajjud", "witar", "juma", "eid",
    "qibla", "kaaba", "madina", "makkah", "tawbah", "istighfar", "salam"
]

EMERGENCY_KEYWORDS = [
    "emergency", "urgent", "khatra", "khatarnak", "bachao", "madad",
    "hospital", "doctor", "accident", "police", "fire", "ambulance",
    "otp", "payment failed", "transaction failed",
    "ami bimar", "abu bimar", "kisi ko kuch ho gaya"
]

DEFAULT_CITY = "Lahore"
DEFAULT_COUNTRY = "Pakistan"


class HifzMode:
    LOG_FILE = "security/hifz_log.json"
    PRAYER_CACHE_FILE = "security/prayer_cache.json"

    def __init__(self):
        self.is_active = False
        self.start_time = None
        self.end_time = None
        self.duration_minutes = 0
        self.session_count = 0
        self.city = DEFAULT_CITY
        self.country = DEFAULT_COUNTRY
        self.today_prayers = {}
        self.prayer_date = None
        self.load_log()

    def load_log(self):
        if os.path.exists(self.LOG_FILE):
            try:
                with open(self.LOG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.session_count = data.get("total_sessions", 0)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 56, _e)
                pass

    def save_log(self, action, duration=0):
        try:
            data = {"total_sessions": self.session_count, "history": []}
            if os.path.exists(self.LOG_FILE):
                with open(self.LOG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
            if "history" not in data:
                data["history"] = []
            data["history"].append({
                "action": action,
                "timestamp": datetime.now().isoformat(),
                "duration_minutes": duration
            })
            data["total_sessions"] = self.session_count
            os.makedirs(os.path.dirname(self.LOG_FILE), exist_ok=True)
            with open(self.LOG_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[Hifz] Log error: {e}")

    # ============ NAMAZ TIMES ============
    def fetch_prayer_times(self):
        today = datetime.now().strftime("%d-%m-%Y")

        if os.path.exists(self.PRAYER_CACHE_FILE):
            try:
                with open(self.PRAYER_CACHE_FILE, "r", encoding="utf-8") as f:
                    cache = json.load(f)
                if cache.get("date") == today:
                    self.today_prayers = cache.get("timings", {})
                    self.prayer_date = today
                    return True
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 91, _e)
                pass

        try:
            url = f"http://api.aladhan.com/v1/timingsByCity?city={self.city}&country={self.country}&method=1"
            res = requests.get(url, timeout=8)
            if res.status_code == 200:
                data = res.json()
                timings = data["data"]["timings"]
                self.today_prayers = {
                    "Fajr": timings["Fajr"],
                    "Sunrise": timings["Sunrise"],
                    "Dhuhr": timings["Dhuhr"],
                    "Asr": timings["Asr"],
                    "Maghrib": timings["Maghrib"],
                    "Isha": timings["Isha"]
                }
                self.prayer_date = today
                os.makedirs(os.path.dirname(self.PRAYER_CACHE_FILE), exist_ok=True)
                with open(self.PRAYER_CACHE_FILE, "w", encoding="utf-8") as f:
                    json.dump({"date": today, "timings": self.today_prayers}, f, indent=2)
                return True
        except Exception as e:
            print(f"[Hifz] Prayer fetch error: {e}")
        return False

    def get_next_prayer(self):
        if not self.today_prayers:
            self.fetch_prayer_times()
        if not self.today_prayers:
            return None

        now = datetime.now()
        prayers_order = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]

        for name in prayers_order:
            time_str = self.today_prayers.get(name)
            if not time_str:
                continue
            try:
                p_time = datetime.strptime(time_str, "%H:%M").replace(
                    year=now.year, month=now.month, day=now.day
                )
                if p_time > now:
                    diff = p_time - now
                    minutes = int(diff.total_seconds() / 60)
                    hours = minutes // 60
                    mins = minutes % 60
                    return {
                        "name": name,
                        "time": time_str,
                        "in_minutes": minutes,
                        "in_hours": hours,
                        "in_mins": mins
                    }
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 146, _e)
                continue
        return None

    def get_prayer_summary(self):
        if not self.today_prayers:
            self.fetch_prayer_times()
        if not self.today_prayers:
            return "Namaz times available nahi hain. Internet check karein."
        lines = [f"🕌 Aaj ki Namaz Timings ({self.city}):"]
        for name, time in self.today_prayers.items():
            lines.append(f"   {name}: {time}")
        nxt = self.get_next_prayer()
        if nxt:
            lines.append(f"\n⏰ Agli Namaz: {nxt['name']} ({nxt['in_hours']}h {nxt['in_mins']}m baad)")
        return "\n".join(lines)

    # ============ HIFZ MODE ============
    def activate(self, duration_minutes=0):
        self.is_active = True
        self.start_time = datetime.now()
        self.duration_minutes = duration_minutes
        if duration_minutes > 0:
            self.end_time = self.start_time + timedelta(minutes=duration_minutes)
        else:
            self.end_time = None

        self.session_count += 1
        self.save_log("activated", duration_minutes)
        self.fetch_prayer_times()
        self._enable_focus_assist()

        msg = "🕌 Hifz Mode ON. Koi notification nahi aayegi."
        if duration_minutes > 0:
            msg += f"\n⏰ Auto end: {duration_minutes} min baad."

        nxt = self.get_next_prayer()
        if nxt:
            msg += f"\n🕌 Agli Namaz: {nxt['name']} ({nxt['in_hours']}h {nxt['in_mins']}m)"
        return msg

    def deactivate(self):
        duration = 0
        if self.start_time:
            duration = int((datetime.now() - self.start_time).total_seconds() / 60)
        self.is_active = False
        self.start_time = None
        self.end_time = None
        self.duration_minutes = 0
        self.save_log("deactivated", duration)
        self._disable_focus_assist()
        return f"🕌 Hifz Mode OFF. Session: {duration} min."

    def check_auto_end(self):
        if self.is_active and self.end_time:
            if datetime.now() >= self.end_time:
                return self.deactivate()
        return None

    def is_emergency(self, text):
        if not text:
            return False
        text_lower = text.lower()
        return any(kw in text_lower for kw in EMERGENCY_KEYWORDS)

    def is_islamic(self, text):
        if not text:
            return False
        text_lower = text.lower()
        return any(kw in text_lower for kw in ISLAMIC_KEYWORDS)

    def should_respond(self, text):
        if not self.is_active:
            return True
        return self.is_islamic(text) or self.is_emergency(text)

    def get_status(self):
        if not self.is_active:
            nxt = self.get_next_prayer()
            if nxt:
                return f"Hifz OFF | Agli Namaz: {nxt['name']} ({nxt['in_hours']}h {nxt['in_mins']}m)"
            return "Hifz OFF"

        elapsed = 0
        if self.start_time:
            elapsed = int((datetime.now() - self.start_time).total_seconds() / 60)
        remaining = ""
        if self.end_time:
            left = int((self.end_time - datetime.now()).total_seconds() / 60)
            remaining = f" | Remaining: {left} min"

        nxt = self.get_next_prayer()
        prayer_info = ""
        if nxt:
            prayer_info = f" | Agli: {nxt['name']} ({nxt['in_mins']}m)"

        return f"Hifz ON | Elapsed: {elapsed}m{remaining}{prayer_info}"

    def _enable_focus_assist(self):
        try:
            os.system('powershell -Command "Set-ItemProperty -Path \'HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Notifications\\Settings\' -Name NOC_GLOBAL_SETTING_TOASTS_ENABLED -Value 0"')
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 247, _e)
            pass

    def _disable_focus_assist(self):
        try:
            os.system('powershell -Command "Set-ItemProperty -Path \'HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Notifications\\Settings\' -Name NOC_GLOBAL_SETTING_TOASTS_ENABLED -Value 1"')
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 253, _e)
            pass