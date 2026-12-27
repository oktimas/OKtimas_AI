"""
OKtimas Daily Monitor - Top Level v1.0
Din bhar jo kuch aata hai - sab note karta hai
"""
import os
import json
import threading
import time
from datetime import datetime, timedelta

try:
    import pyperclip
    CLIPBOARD_AVAILABLE = True
except:
    CLIPBOARD_AVAILABLE = False

try:
    import pygetwindow as gw
    WINDOW_AVAILABLE = True
except:
    WINDOW_AVAILABLE = False


class DailyMonitor:
    LOG_DIR = "monitoring/logs"

    def __init__(self):
        os.makedirs(self.LOG_DIR, exist_ok=True)
        self.running = False
        self.thread = None
        self.last_clipboard = ""
        self.last_window = ""
        self.events = []
        self.today_file = self._get_today_file()
        self._load_today()

    def _get_today_file(self):
        today = datetime.now().strftime("%Y-%m-%d")
        return os.path.join(self.LOG_DIR, f"day_{today}.json")

    def _load_today(self):
        if os.path.exists(self.today_file):
            try:
                with open(self.today_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.events = data.get("events", [])
            except:
                self.events = []

    def _save(self):
        try:
            with open(self.today_file, "w", encoding="utf-8") as f:
                json.dump({
                    "date": datetime.now().strftime("%Y-%m-%d"),
                    "total_events": len(self.events),
                    "events": self.events[-1000:]
                }, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[Monitor] Save error: {e}")

    def log_event(self, event_type, content, source=""):
        event = {
            "time": datetime.now().strftime("%H:%M:%S"),
            "datetime": datetime.now().isoformat(),
            "type": event_type,
            "content": str(content)[:500],
            "source": source
        }
        self.events.append(event)
        self._save()
        return event

    def _check_clipboard(self):
        if not CLIPBOARD_AVAILABLE:
            return
        try:
            current = pyperclip.paste()
            if current and current != self.last_clipboard and len(current) > 3:
                self.last_clipboard = current
                self.log_event("clipboard", current, "system")
        except:
            pass

    def _check_window(self):
        if not WINDOW_AVAILABLE:
            return
        try:
            active = gw.getActiveWindow()
            if active and active.title:
                title = active.title
                if title != self.last_window and len(title) > 2:
                    self.last_window = title
                    self.log_event("window", title, "desktop")
        except:
            pass

    def _monitor_loop(self, hifz_check_func=None):
        while self.running:
            try:
                self._check_clipboard()
                if int(time.time()) % 10 == 0:
                    self._check_window()
                if hifz_check_func:
                    hifz_check_func()
                time.sleep(5)
            except Exception as e:
                print(f"[Monitor] Loop error: {e}")
                time.sleep(10)

    def start(self, hifz_check_func=None):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(
            target=self._monitor_loop,
            args=(hifz_check_func,),
            daemon=True
        )
        self.thread.start()
        print("[Monitor] Daily Monitor started.")

    def stop(self):
        self.running = False
        self._save()

    def get_today_summary(self):
        if not self.events:
            return "Hassan Bhai, aaj koi event log nahi hua."
        counts = {}
        for e in self.events:
            t = e["type"]
            counts[t] = counts.get(t, 0) + 1
        lines = [f"📊 Aaj ka Daily Report ({len(self.events)} events):"]
        type_names = {
            "clipboard": "📋 Clipboard",
            "window": "🖥️ Window",
            "message": "💬 Messages",
            "call": "📞 Calls",
            "email": "📧 Emails",
            "file": "📁 Files",
            "note": "📝 Notes"
        }
        for t, c in counts.items():
            lines.append(f"  {type_names.get(t, t)}: {c}")
        lines.append("\n🕐 Latest 5 events:")
        for e in self.events[-5:]:
            lines.append(f"  [{e['time']}] {e['type']}: {e['content'][:60]}")
        return "\n".join(lines)

    def get_by_type(self, event_type):
        filtered = [e for e in self.events if e["type"] == event_type]
        if not filtered:
            return f"Hassan Bhai, aaj koi {event_type} nahi aya."
        lines = [f"📋 Aaj ke {event_type} ({len(filtered)}):"]
        for e in filtered[-20:]:
            lines.append(f"  [{e['time']}] {e['content'][:80]}")
        return "\n".join(lines)

    def get_recent(self, minutes=60):
        cutoff = datetime.now() - timedelta(minutes=minutes)
        recent = []
        for e in self.events:
            try:
                t = datetime.fromisoformat(e["datetime"])
                if t >= cutoff:
                    recent.append(e)
            except:
                pass
        if not recent:
            return f"Hassan Bhai, pichle {minutes} minute mein kuch nahi aya."
        lines = [f"🕐 Pichle {minutes} minute ke events ({len(recent)}):"]
        for e in recent:
            lines.append(f"  [{e['time']}] {e['type']}: {e['content'][:60]}")
        return "\n".join(lines)

    def clear_today(self):
        self.events = []
        self._save()
        return "Aaj ka daily log clear ho gaya."