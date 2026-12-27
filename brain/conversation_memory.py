"""
OKTIMAS CONVERSATION MEMORY v2.0 — TOP LEVEL
Har lafz yaad, smart search, auto-tag, time-aware
"""
import os
import json
import re
import secrets
import threading
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timedelta
from difflib import SequenceMatcher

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



class ConversationMemory:
    MEMORY_FILE = "brain/conversation_history.json"
    TOPICS_FILE = "brain/memory_topics.json"
    SUMMARY_FILE = "brain/memory_summaries.json"
    DASHBOARD_SESSIONS_FILE = "brain/dashboard_sessions.json"

    TOPIC_KEYWORDS = {
        "hifz": ["hifz", "sabaq", "sabqi", "manzil", "tajweed", "quran", "surah", "ayah"],
        "namaz": ["namaz", "prayer", "salah", "fajr", "dhuhr", "asr", "maghrib", "isha", "wudu"],
        "islamic": ["islam", "dua", "hadith", "sunnah", "halal", "haram", "masjid", "allah"],
        "coding": ["python", "code", "programming", "function", "class", "error", "debug"],
        "business": ["business", "client", "deal", "profit", "amazon", "shopify", "trading"],
        "money": ["paisa", "money", "dollar", "rupee", "payment", "bank", "bitcoin"],
        "health": ["health", "medicine", "doctor", "hospital", "sick", "bimar"],
        "family": ["abu", "walid", "father", "mother", "ammi", "bhai", "behen", "family"],
        "pc": ["screenshot", "click", "type", "youtube", "chrome", "notepad", "gmail"],
        "personal": ["pasand", "favorite", "like", "prefer", "rang", "khana"]
    }

    def __init__(self):
        self.history = self._load(self.MEMORY_FILE, [])
        self.topics = self._load(self.TOPICS_FILE, {})
        self.summaries = self._load(self.SUMMARY_FILE, {})
        self.sessions = self._load_dashboard_sessions()
        self._session_id = ContextVar("oktimas_dashboard_session", default=None)
        self._session_lock = threading.RLock()

    def _load_dashboard_sessions(self):
        if not os.path.exists(self.DASHBOARD_SESSIONS_FILE):
            return {}
        with open(self.DASHBOARD_SESSIONS_FILE, "r", encoding="utf-8") as session_file:
            data = json.load(session_file)
        if not isinstance(data, dict) or any(
            not isinstance(session_id, str)
            or not isinstance(value, dict)
            or value.get("id") != session_id
            or not isinstance(value.get("title"), str)
            or not isinstance(value.get("created_at"), str)
            or not isinstance(value.get("updated_at"), str)
            or not isinstance(value.get("messages"), list)
            or any(
                not isinstance(message, dict)
                or not isinstance(message.get("role"), str)
                or not isinstance(message.get("message"), str)
                or not isinstance(message.get("timestamp"), str)
                for message in value.get("messages", [])
            )
            for session_id, value in data.items()
        ):
            raise ValueError("Dashboard chat session file has an invalid structure")
        return data

    def _save_dashboard_sessions(self):
        parent = os.path.dirname(self.DASHBOARD_SESSIONS_FILE)
        os.makedirs(parent, exist_ok=True)
        temporary = self.DASHBOARD_SESSIONS_FILE + ".tmp"
        try:
            with open(temporary, "w", encoding="utf-8") as session_file:
                json.dump(self.sessions, session_file, ensure_ascii=False, indent=2)
            os.replace(temporary, self.DASHBOARD_SESSIONS_FILE)
        except OSError:
            try:
                if os.path.exists(temporary):
                    os.remove(temporary)
            except OSError as cleanup_error:
                _sf_log(__file__, 0, cleanup_error)
            raise

    def create_dashboard_session(self):
        now = datetime.now().isoformat()
        with self._session_lock:
            session_id = secrets.token_urlsafe(18)
            self.sessions[session_id] = {
                "id": session_id,
                "title": "Nayi chat",
                "created_at": now,
                "updated_at": now,
                "messages": [],
            }
            try:
                self._save_dashboard_sessions()
            except Exception:
                del self.sessions[session_id]
                raise
        return self.get_dashboard_session(session_id)

    def list_dashboard_sessions(self):
        with self._session_lock:
            sessions = [
                {
                    "id": session["id"],
                    "title": session["title"],
                    "created_at": session["created_at"],
                    "updated_at": session["updated_at"],
                    "message_count": len(session["messages"]),
                }
                for session in self.sessions.values()
            ]
        return sorted(sessions, key=lambda session: session["updated_at"], reverse=True)

    def get_dashboard_session(self, session_id):
        with self._session_lock:
            session = self.sessions.get(session_id)
            if session is None:
                return None
            return {
                "id": session["id"],
                "title": session["title"],
                "created_at": session["created_at"],
                "updated_at": session["updated_at"],
                "messages": list(session["messages"]),
            }

    @contextmanager
    def dashboard_session(self, session_id):
        with self._session_lock:
            if session_id not in self.sessions:
                raise KeyError("Chat session not found")
        token = self._session_id.set(session_id)
        try:
            yield
        finally:
            self._session_id.reset(token)

    def _load(self, path, default):
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 40, _e)
                pass
        return default

    def _save(self, path, data):
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[Memory] Save error: {e}")

    def _extract_topics(self, text):
        text_lower = text.lower()
        found = []
        for topic, keywords in self.TOPIC_KEYWORDS.items():
            if any(kw in text_lower for kw in keywords):
                found.append(topic)
        return found

    def _score_importance(self, text):
        score = 1
        text_lower = text.lower()
        if any(w in text_lower for w in ["mera naam", "mera", "meri", "mere"]):
            score += 1
        if any(w in text_lower for w in ["pasand", "favorite", "hamesha", "kabhi"]):
            score += 1
        if any(w in text_lower for w in ["decide", "wada", "commitment", "zaroor"]):
            score += 1
        if len(text) > 100:
            score += 1
        return min(score, 5)

    def add(self, role, message):
        session_id = self._session_id.get()
        if session_id is not None:
            with self._session_lock:
                session = self.sessions.get(session_id)
                if session is None:
                    raise KeyError("Active chat session no longer exists")
                entry = {
                    "id": len(session["messages"]),
                    "timestamp": datetime.now().isoformat(),
                    "role": role,
                    "message": str(message),
                }
                session["messages"].append(entry)
                previous_updated_at = session["updated_at"]
                previous_title = session["title"]
                session["updated_at"] = entry["timestamp"]
                if role == "user" and session["title"] == "Nayi chat":
                    session["title"] = str(message).strip().replace("\n", " ")[:60] or "Nayi chat"
                try:
                    self._save_dashboard_sessions()
                except Exception:
                    session["messages"].pop()
                    session["updated_at"] = previous_updated_at
                    session["title"] = previous_title
                    raise
                return entry

        entry = {
            "id": len(self.history),
            "timestamp": datetime.now().isoformat(),
            "role": role,
            "message": message,
            "topics": self._extract_topics(message),
            "importance": self._score_importance(message) if role == "user" else 3
        }
        self.history.append(entry)

        for topic in entry["topics"]:
            if topic not in self.topics:
                self.topics[topic] = []
            self.topics[topic].append(entry["id"])

        if len(self.history) > 20000:
            self.history = self.history[-20000:]
            self._reindex()

        self._save(self.MEMORY_FILE, self.history)
        self._save(self.TOPICS_FILE, self.topics)
        return entry

    def _reindex(self):
        self.topics = {}
        for entry in self.history:
            for topic in entry.get("topics", []):
                if topic not in self.topics:
                    self.topics[topic] = []
                self.topics[topic].append(entry["id"])

    def get_context(self, current_query="", n=20):
        session_id = self._session_id.get()
        if session_id is not None:
            with self._session_lock:
                session = self.sessions.get(session_id)
                history = list(session["messages"]) if session else []
        else:
            history = self.history
        if not history:
            return ""

        recent = history[-5:]
        query_topics = set(self._extract_topics(current_query))

        relevant = []
        if query_topics:
            for entry in reversed(history[:-5]):
                if set(entry.get("topics", [])) & query_topics:
                    relevant.append(entry)
                    if len(relevant) >= n:
                        break

        important = []
        for entry in reversed(history[:-5]):
            if entry.get("importance", 1) >= 4:
                important.append(entry)
                if len(important) >= 5:
                    break

        combined = {}
        for e in recent + relevant + important:
            combined[e["id"]] = e

        sorted_msgs = sorted(combined.values(), key=lambda x: x["id"])

        lines = ["[PICHLI BAAT-CHEET — yaad rakho]:"]
        for entry in sorted_msgs:
            role = "Hassan Ali" if entry["role"] == "user" else "Oktimas"
            ts = entry["timestamp"][11:16]
            msg = entry["message"][:200]
            lines.append(f"[{ts}] {role}: {msg}")

        return "\n".join(lines)

    def search(self, keyword, limit=15):
        keyword_lower = keyword.lower()
        results = []

        for entry in reversed(self.history):
            score = 0
            msg_lower = entry["message"].lower()

            if keyword_lower in msg_lower:
                score = 1.0
            else:
                ratio = SequenceMatcher(None, keyword_lower, msg_lower[:100]).ratio()
                if ratio > 0.6:
                    score = ratio

            if keyword_lower in entry.get("topics", []):
                score = max(score, 0.9)

            if score > 0.6:
                results.append((score, entry))
                if len(results) >= limit:
                    break

        results.sort(key=lambda x: (-x[0], -x[1]["id"]))

        if not results:
            return f"'{keyword}' ke baare mein kuch nahi mila."

        lines = [f"🔍 '{keyword}' — {len(results)} results:"]
        for score, entry in results[:limit]:
            role = "Hassan Ali" if entry["role"] == "user" else "Oktimas"
            ts = entry["timestamp"][:16].replace("T", " ")
            preview = entry["message"][:120]
            lines.append(f"  [{ts}] {role}: {preview}")
        return "\n".join(lines)

    def get_by_time(self, period):
        now = datetime.now()

        if period in ["aaj", "today"]:
            cutoff = now.replace(hour=0, minute=0, second=0, microsecond=0)
            end = now
        elif period in ["kal", "yesterday"]:
            cutoff = (now - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
            end = (now - timedelta(days=1)).replace(hour=23, minute=59, second=59)
        elif period in ["hafte", "week"]:
            cutoff = now - timedelta(days=7)
            end = now
        elif period in ["mahine", "month"]:
            cutoff = now - timedelta(days=30)
            end = now
        elif period in ["saal", "year"]:
            cutoff = now - timedelta(days=365)
            end = now
        elif period in ["pichla", "last"]:
            cutoff = now - timedelta(hours=1)
            end = now
        else:
            cutoff = now - timedelta(hours=24)
            end = now

        filtered = []
        for entry in self.history:
            try:
                ts = datetime.fromisoformat(entry["timestamp"])
                if cutoff <= ts <= end:
                    filtered.append(entry)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 209, _e)
                continue

        if not filtered:
            return f"'{period}' mein koi baat-cheet nahi hui."

        lines = [f"🕐 '{period}' ki baat-cheet ({len(filtered)} messages):"]
        for entry in filtered[-30:]:
            role = "Hassan Ali" if entry["role"] == "user" else "Oktimas"
            ts = entry["timestamp"][11:16]
            lines.append(f"  [{ts}] {role}: {entry['message'][:100]}")
        return "\n".join(lines)

    def get_stats(self):
        if not self.history:
            return "Abhi koi baat-cheet save nahi."

        user_msgs = sum(1 for e in self.history if e["role"] == "user")
        first = self.history[0]["timestamp"][:10]
        last = self.history[-1]["timestamp"][:10]
        imp_count = sum(1 for e in self.history if e.get("importance", 0) >= 4)

        topic_lines = []
        for topic, ids in sorted(self.topics.items(), key=lambda x: -len(x[1]))[:10]:
            topic_lines.append(f"     • {topic}: {len(ids)} baatein")

        return (
            f"🧠 YAADDASHT STATS:\n"
            f"   Total messages: {len(self.history)}\n"
            f"   Tumhare sawal: {user_msgs}\n"
            f"   Ahem baatein: {imp_count}\n"
            f"   Pehla din: {first}\n"
            f"   Aakhri din: {last}\n"
            f"   Topics:\n" + "\n".join(topic_lines)
        )

    def get_topic(self, topic):
        topic = topic.lower()
        if topic not in self.topics:
            return f"'{topic}' topic nahi mila."
        ids = self.topics[topic]
        entries = [self.history[i] for i in ids if i < len(self.history)]
        if not entries:
            return f"'{topic}' ke baare mein koi baat nahi."
        lines = [f"🏷️ {topic} ({len(entries)} messages):"]
        for entry in entries[-20:]:
            role = "Hassan Ali" if entry["role"] == "user" else "Oktimas"
            ts = entry["timestamp"][:16].replace("T", " ")
            lines.append(f"  [{ts}] {role}: {entry['message'][:100]}")
        return "\n".join(lines)

    def clear(self):
        self.history = []
        self.topics = {}
        self.summaries = {}
        self._save(self.MEMORY_FILE, [])
        self._save(self.TOPICS_FILE, {})
        self._save(self.SUMMARY_FILE, {})
        return "Yaaddasht clear ho gayi."


conversation_memory = ConversationMemory()