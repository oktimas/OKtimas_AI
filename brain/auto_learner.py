"""
OKtimas Auto-Learner - Top Level v1.0
Roz naya seekhe aur khud ko update kare
"""
import os
import json
import requests
from datetime import datetime, timedelta
from brain.capability_registry import capability_registry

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



class AutoLearner:
    """Roz duniya scan kare, naya seekhe, khud add kare."""

    LEARN_FILE = "brain/auto_learner.json"

    SOURCES = {
        "ai_models": "https://huggingface.co/api/models?sort=trending&limit=10",
        "ai_tools": "https://news.ycombinator.com/rss",
        "tech_news": "https://feeds.feedburner.com/TechCrunch",
    }

    CAPABILITY_KEYWORDS = [
        "api", "tool", "model", "framework", "library", "service",
        "platform", "sdk", "plugin", "extension", "agent", "ai",
        "automation", "integration", "connector"
    ]

    def __init__(self):
        self.data = self._load()
        self.last_run = self.data.get("last_run")

    def _load(self):
        if os.path.exists(self.LEARN_FILE):
            try:
                with open(self.LEARN_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 38, _e)
                pass
        return {"last_run": None, "learned": [], "total_learned": 0}

    def _save(self):
        try:
            os.makedirs(os.path.dirname(self.LEARN_FILE), exist_ok=True)
            with open(self.LEARN_FILE, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[AutoLearner] Save error: {e}")

    def should_learn_today(self):
        if not self.last_run:
            return True
        try:
            last = datetime.fromisoformat(self.last_run)
            return (datetime.now() - last) > timedelta(hours=20)
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 56, _e)
            return True

    def scan_huggingface(self):
        new_items = []
        try:
            res = requests.get(self.SOURCES["ai_models"], timeout=10)
            if res.status_code == 200:
                models = res.json()
                for m in models[:5]:
                    name = m.get("modelId", m.get("id", ""))
                    if name:
                        cap_name = f"ai_model:{name}"
                        new_items.append(cap_name)
        except Exception as e:
            print(f"[AutoLearner] HF error: {e}")
        return new_items

    def scan_news(self):
        new_items = []
        try:
            res = requests.get(self.SOURCES["ai_tools"], timeout=10)
            if res.status_code == 200:
                text = res.text.lower()
                for kw in self.CAPABILITY_KEYWORDS[:5]:
                    if kw in text:
                        new_items.append(f"trending:{kw}")
        except Exception as e:
            print(f"[AutoLearner] News error: {e}")
        return new_items[:3]

    def learn_new(self, item_name):
        if item_name in self.data["learned"]:
            return False
        result = capability_registry.discover_and_add(item_name)
        self.data["learned"].append(item_name)
        self.data["total_learned"] += 1
        self.data["learned"] = self.data["learned"][-500:]
        print(f"[AutoLearner] Seekha: {item_name}")
        return True

    def run_daily_learning(self):
        if not self.should_learn_today():
            return "Aaj ka seekh chuka hoon."
        print("[AutoLearner] Aaj ka seekhna shuru...")
        learned_count = 0
        for item in self.scan_huggingface():
            if self.learn_new(item):
                learned_count += 1
        for item in self.scan_news():
            if self.learn_new(item):
                learned_count += 1
        self.data["last_run"] = datetime.now().isoformat()
        self._save()
        return f"Aaj {learned_count} nayi cheezein seekhin. Total: {self.data['total_learned']}"

    def get_report(self):
        return (
            f"🧠 Auto-Learner Report:\n"
            f"   Total Seekha: {self.data['total_learned']}\n"
            f"   Last Run: {self.last_run or 'Kabhi nahi'}\n"
            f"   Recent: {', '.join(self.data['learned'][-5:]) or 'Kuch nahi'}"
        )


auto_learner = AutoLearner()