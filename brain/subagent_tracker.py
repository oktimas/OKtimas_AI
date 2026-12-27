"""Subagent execution tracker ported from the research-agent demo.

Upgrade over the original: framework-agnostic, thread-safe, append-only JSONL,
credential redaction, bounded memory, and an aggregate summary for the
dashboard.
"""
import atexit
import json
import re
import threading
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

_SECRET_KEY_RE = re.compile(
    r"(?i)\b(api[_-]?key|apikey|token|secret|password|passwd|authorization)\b"
    r"(\s*[:=]\s*)(['\"]?)([^\s,'\"]{6,})"
)
_BEARER_RE = re.compile(r"(?i)\b(bearer\s+)([A-Za-z0-9._\-]{8,})")
_PROVIDER_KEY_RE = re.compile(r"\b(sk|pk|gsk|hf|xai)-[A-Za-z0-9_\-]{12,}\b")
_SENSITIVE_KEY_RE = re.compile(
    r"(?i)(^|[^a-z])(api[_-]?key|apikey|access[_-]?key|secret[_-]?key|"
    r"access[_-]?token|refresh[_-]?token|auth[_-]?token|token|secret|"
    r"client[_-]?secret|password|passwd|authorization|credentials?|cookie)([^a-z]|$)"
)
_MAX_TEXT = 2000


def _mask(value):
    text = str(value)
    return "***" + text[-4:] if len(text) > 8 else "***"


def _is_sensitive_key(key):
    return bool(_SENSITIVE_KEY_RE.search(str(key)))


def redact(value, depth=0):
    """Return a copy with credential-like strings and secret fields masked."""
    if depth > 6:
        return "[truncated]"
    if isinstance(value, dict):
        cleaned = {}
        for key, item in list(value.items())[:50]:
            text_key = str(key)
            if _is_sensitive_key(text_key):
                if item is None:
                    cleaned[text_key] = None
                elif isinstance(item, str):
                    cleaned[text_key] = _mask(item)
                else:
                    cleaned[text_key] = "[redacted]"
            else:
                cleaned[text_key] = redact(item, depth + 1)
        return cleaned
    if isinstance(value, (list, tuple)):
        return [redact(item, depth + 1) for item in list(value)[:50]]
    if not isinstance(value, str):
        return value
    text = value[:_MAX_TEXT]
    text = _BEARER_RE.sub(lambda match: match.group(1) + _mask(match.group(2)), text)
    text = _SECRET_KEY_RE.sub(
        lambda match: f"{match.group(1)}{match.group(2)}{match.group(3)}{_mask(match.group(4))}",
        text,
    )
    text = _PROVIDER_KEY_RE.sub(lambda match: _mask(match.group(0)), text)
    return text


def _now():
    return datetime.now().isoformat(timespec="seconds")


@dataclass
class ToolCallRecord:
    timestamp: str
    tool_name: str
    tool_input: dict
    tool_use_id: str
    subagent_type: str
    parent_tool_use_id: str = ""
    tool_output: object = None
    error: str = ""
    ended_at: str = ""


@dataclass
class SubagentSession:
    subagent_type: str
    parent_tool_use_id: str
    spawned_at: str
    description: str
    prompt_preview: str
    subagent_id: str
    tool_calls: list = field(default_factory=list)


class SubagentTracker:
    def __init__(self, transcript_writer=None, session_dir=None,
                 log_name="tool_calls.jsonl", max_calls_per_session=200,
                 max_sessions=100):
        self.sessions = {}
        self.tool_call_records = {}
        self.subagent_counters = defaultdict(int)
        self.transcript_writer = transcript_writer
        self.max_calls_per_session = max(1, int(max_calls_per_session))
        self.max_sessions = max(1, int(max_sessions))
        self._current_parent_id = None
        self._lock = threading.RLock()
        self._log_file = None
        self.log_path = None
        if session_dir:
            self.log_path = Path(session_dir) / log_name
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            self._log_file = self.log_path.open("a", encoding="utf-8")

    def close(self):
        with self._lock:
            if self._log_file:
                self._log_file.close()
                self._log_file = None

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        self.close()

    def register_subagent_spawn(self, tool_use_id, subagent_type, description, prompt):
        subagent_type = str(subagent_type or "agent")
        with self._lock:
            self.subagent_counters[subagent_type] += 1
            subagent_id = f"{subagent_type.upper()}-{self.subagent_counters[subagent_type]}"
            session = SubagentSession(
                subagent_type=subagent_type,
                parent_tool_use_id=str(tool_use_id),
                spawned_at=_now(),
                description=str(description or "")[:300],
                prompt_preview=redact(str(prompt or "")[:300]),
                subagent_id=subagent_id,
            )
            self.sessions[str(tool_use_id)] = session
            while len(self.sessions) > self.max_sessions:
                oldest_key = next(iter(self.sessions))
                oldest = self.sessions.pop(oldest_key, None)
                for dropped in (oldest.tool_calls if oldest else []):
                    self.tool_call_records.pop(dropped.tool_use_id, None)
        self._log_event({
            "event": "subagent_spawn",
            "agent_id": subagent_id,
            "agent_type": subagent_type,
            "parent_tool_use_id": str(tool_use_id),
            "description": session.description,
        })
        self._write(f"\n🚀 SUBAGENT SPAWNED: {subagent_id} — {session.description}")
        return subagent_id

    def set_current_context(self, parent_tool_use_id):
        self._current_parent_id = str(parent_tool_use_id) if parent_tool_use_id else None

    def record_tool_start(self, tool_use_id, tool_name, tool_input=None, parent_id=None):
        tool_use_id = str(tool_use_id)
        tool_name = str(tool_name or "unknown")
        safe_input = redact(tool_input or {})
        with self._lock:
            parent = parent_id or self._current_parent_id
            session = self.sessions.get(str(parent)) if parent else None
            record = ToolCallRecord(
                timestamp=_now(),
                tool_name=tool_name,
                tool_input=safe_input,
                tool_use_id=tool_use_id,
                subagent_type=session.subagent_type if session else "lead",
                parent_tool_use_id=session.parent_tool_use_id if session else "",
            )
            self.tool_call_records[tool_use_id] = record
            agent_id = "MAIN AGENT"
            if session:
                session.tool_calls.append(record)
                if len(session.tool_calls) > self.max_calls_per_session:
                    overflow = len(session.tool_calls) - self.max_calls_per_session
                    dropped = session.tool_calls[:overflow]
                    session.tool_calls = session.tool_calls[overflow:]
                    for old in dropped:
                        self.tool_call_records.pop(old.tool_use_id, None)
                agent_id = session.subagent_id
        self._write(f"[{agent_id}] → {tool_name}")
        self._log_event({
            "event": "tool_call_start",
            "tool_use_id": tool_use_id,
            "agent_id": agent_id,
            "agent_type": record.subagent_type,
            "tool_name": tool_name,
            "tool_input": safe_input,
        })
        return record

    def record_tool_end(self, tool_use_id, output=None, error=""):
        tool_use_id = str(tool_use_id)
        with self._lock:
            record = self.tool_call_records.get(tool_use_id)
            if record is None:
                return None
            record.ended_at = _now()
            record.tool_output = redact(output) if output is not None else None
            record.error = redact(str(error))[:500] if error else ""
            session = self.sessions.get(record.parent_tool_use_id)
            agent_id = session.subagent_id if session else "MAIN AGENT"
        self._log_event({
            "event": "tool_call_complete",
            "tool_use_id": tool_use_id,
            "agent_id": agent_id,
            "tool_name": record.tool_name,
            "success": not record.error,
            "error": record.error,
            "output_size": len(str(output)) if output is not None else 0,
        })
        return record

    async def pre_tool_use_hook(self, hook_input, tool_use_id, context=None):
        self.record_tool_start(
            tool_use_id,
            hook_input.get("tool_name", "unknown"),
            hook_input.get("tool_input") or {},
        )
        return {"continue_": True}

    async def post_tool_use_hook(self, hook_input, tool_use_id, context=None):
        response = hook_input.get("tool_response")
        error = ""
        if isinstance(response, dict):
            error = response.get("error") or ""
        self.record_tool_end(tool_use_id, response, error)
        return {"continue_": True}

    def summary(self):
        with self._lock:
            sessions = []
            calls = 0
            errors = 0
            for session in self.sessions.values():
                call_count = len(session.tool_calls)
                error_count = sum(1 for item in session.tool_calls if item.error)
                calls += call_count
                errors += error_count
                sessions.append({
                    "id": session.subagent_id,
                    "type": session.subagent_type,
                    "description": session.description,
                    "spawned_at": session.spawned_at,
                    "calls": call_count,
                    "errors": error_count,
                })
        return {
            "sessions": sessions,
            "totals": {
                "sessions": len(sessions),
                "calls": calls,
                "errors": errors,
            },
        }

    def _write(self, message):
        writer = self.transcript_writer
        if writer is None:
            return
        try:
            writer.write(message)
        except Exception:
            pass

    def _log_event(self, payload):
        payload = {"ts": _now(), **payload}
        with self._lock:
            if not self._log_file:
                return
            self._log_file.write(json.dumps(payload, ensure_ascii=False) + "\n")
            self._log_file.flush()


_TRACKER = None
_TRACKER_LOCK = threading.Lock()


def default_log_dir():
    return Path(__file__).resolve().parent.parent / "logs" / "subagents"


def get_tracker(session_dir=None):
    """Process-wide tracker so swarm runs share one activity log."""
    global _TRACKER
    with _TRACKER_LOCK:
        if _TRACKER is None:
            _TRACKER = SubagentTracker(session_dir=session_dir or default_log_dir())
            atexit.register(_TRACKER.close)
        return _TRACKER


def read_events(limit=50, session_dir=None):
    """Read the newest log events (oldest first) without touching live state."""
    path = Path(session_dir or default_log_dir()) / "tool_calls.jsonl"
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()[-max(1, int(limit)):]
    events = []
    for line in lines:
        try:
            events.append(json.loads(line))
        except ValueError:
            continue
    return events
