"""Redis Agent Memory Server Layer v1.0 — brain/agent_memory_layer.py

Feature adopted: redis/agent-memory-server (**Apache-2.0**, LICENSE verbatim +
ORIGIN.md in `external/redis_agent_memory/`). Upstream V0 validated the model:
two memory tiers — fast **session (working) memory** for the active
conversation, and durable **long-term memory** for extracted facts/preferences/
events — with **background extraction** so the agent loop stays fast, plus
vector search + metadata filters and owner-scoped recall.

Native house port (stdlib-only, offline, no Redis/LiteLLM/OpenAI/FastAPI):

  * `conversation(owner, session_id)` -> user/assistant messages in session tier
  * background queue: `schedule_extraction()` -> `drain()` moves facts to
    long-term tier (reuses Supermemory fact extractor)
  * `create_long_term_memory()` / `search_long_term_memory()` with metadata
    filters and memory_type (fact / preference / event / summary)
  * `recall(question, owner)` -> `RecallResult.as_prompt()` (upstream shape)
  * `update` / `delete` / `forget_session`
  * redacted audit (`super_guard.AuditLog` reuse)

Commands (`agentmem ...`): check | stats | sessions [owner] | messages <sid>
| say <owner> <sid> <text> | extract | drain [n]
| add <owner> <text> [type] | search <query> [owner] [limit]
| recall <query> [owner] | update <id> <text> | forget <id> confirm=yes
| clear_session <owner> <sid> | audit [n]
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/redis/agent-memory-server"
LICENSE = "Apache-2.0"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "agent_memory_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "agent_memory_audit.jsonl"

MAX_TEXT = 100_000
MAX_SESSION_MSGS = 1000
MAX_LONG_TERM = 10_000
MEMORY_TYPES = ("fact", "preference", "event", "summary")

_USAGE = ("agentmem: check | stats | sessions [owner] | messages <sid> | "
          "say <owner> <sid> <text> | extract | drain [n] | "
          "add <owner> <text> [type] | search <query> [owner] [limit] | "
          "recall <query> [owner] | update <id> <text> | "
          "forget <id> confirm=yes | clear_session <owner> <sid> | audit [n]")


def state_path() -> Path:
    p = os.environ.get("OKTIMAS_AGENT_MEMORY_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_AGENT_MEMORY_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _blank() -> Dict[str, Any]:
    return {"version": VERSION, "next_seq": 1, "sessions": {},
            "long_term": {}, "queue": []}


def _load() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
        if not isinstance(s, dict):
            raise ValueError("state is not an object")
    except Exception:
        s = _blank()
    for k, v in _blank().items():
        s.setdefault(k, v)
    return s


def _save(s: Dict[str, Any]) -> None:
    p = state_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def _audit(op: str, args: Dict[str, Any], detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            tool="agent_memory", arguments=args, decision="ok", status="ok",
            risk="low", detail=detail)
    except Exception:
        pass


def _slug(value: str, default: str = "default") -> str:
    v = re.sub(r"[^\w\-]+", "_", str(value or "").strip().casefold()).strip("_")
    return v[:64] or default


def _tokens(text: str) -> List[str]:
    from brain.cognee_memory import _tokens as _tok
    return _tok(text)


def _memory_type(text: str) -> str:
    t = str(text or "").casefold()
    if any(w in t for w in ("prefer", "like", "love", "want")):
        return "preference"
    if any(w in t for w in ("today", "tomorrow", "yesterday", "deadline",
                            "exam", "next week", "-")):
        return "event"
    return "fact"


class RecallResult:
    """Upstream `known.as_prompt()` shape."""
    def __init__(self, rows: List[Dict[str, Any]], question: str = "") -> None:
        self.rows = rows
        self.question = question

    def __bool__(self) -> bool:
        return bool(self.rows)

    def __len__(self) -> int:
        return len(self.rows)

    def __iter__(self):
        return iter(self.rows)

    def as_prompt(self) -> str:
        if not self.rows:
            return ""
        lines = ["AGENT MEMORY (long-term):"]
        for r in self.rows:
            lines.append(f"  [{r.get('memory_type', 'fact')}|{r.get('id', '')[:12]}] "
                         f"{str(r.get('text', ''))[:200]}")
        return "\n".join(lines)


class Conversation:
    """A session-tier conversation for one owner + session_id."""
    def __init__(self, server: "AgentMemoryServer", owner: str, session_id: str) -> None:
        self.server = server
        self.owner = _slug(owner)
        self.session_id = _slug(session_id, "session")

    def add(self, role: str, content: str) -> Dict[str, Any]:
        return self.server.add_message(self.owner, self.session_id,
                                       str(role or "user"), str(content or ""))

    def user(self, content: str) -> Dict[str, Any]:
        return self.add("user", content)

    def assistant(self, content: str) -> Dict[str, Any]:
        return self.add("assistant", content)

    def messages(self, limit: int = 50) -> List[Dict[str, Any]]:
        s = _load()
        key = self.server.session_key(self.owner, self.session_id)
        return s["sessions"].get(key, {}).get("messages", [])[-max(1, min(int(limit), 500)):]


class AgentMemoryServer:
    """Two-tier agent memory with background extraction (house port)."""

    @staticmethod
    def session_key(owner: str, session_id: str) -> str:
        return _slug(owner) + "/" + _slug(session_id, "session")

    def conversation(self, owner: str, session_id: str) -> Conversation:
        return Conversation(self, owner, session_id)

    # -- session tier ---------------------------------------------------
    def add_message(self, owner: str, session_id: str, role: str,
                    content: str) -> Dict[str, Any]:
        text = str(content or "").strip()
        if len(text) < 2:
            return {"ok": False, "error": "content too short"}
        if len(text) > MAX_TEXT:
            return {"ok": False, "error": "content too large"}
        s = _load()
        key = self.session_key(owner, session_id)
        sess = s["sessions"].setdefault(key, {
            "owner": _slug(owner), "session_id": _slug(session_id, "session"),
            "messages": [], "extracted_upto": 0,
            "created": time.time(), "updated": time.time()})
        if len(sess["messages"]) >= MAX_SESSION_MSGS:
            sess["messages"] = sess["messages"][-MAX_SESSION_MSGS // 2:]
            sess["extracted_upto"] = 0
        sess["messages"].append({"role": str(role or "user"),
                                 "content": text, "ts": time.time()})
        sess["updated"] = time.time()
        # background extraction job (mirrors upstream task queue)
        if not any(j["key"] == key for j in s["queue"]):
            jid = "j%08x" % int(s["next_seq"])
            s["next_seq"] += 1
            s["queue"].append({"id": jid, "key": key, "op": "extract",
                               "ts": time.time()})
        _save(s)
        _audit("add_message", {"key": key, "role": role, "chars": len(text)})
        return {"ok": True, "key": key, "messages": len(sess["messages"]),
                "queued": True}

    # -- background extraction -----------------------------------------
    def extract(self, key: str = "") -> Dict[str, Any]:
        """Run extraction immediately for one session or all sessions."""
        from brain.supermemory_layer import _extract_facts
        s = _load()
        keys = [key] if key and key in s["sessions"] else list(s["sessions"])
        created = 0
        for k in keys:
            sess = s["sessions"].get(k)
            if not sess:
                continue
            msgs = sess.get("messages", [])
            start = int(sess.get("extracted_upto", 0))
            for msg in msgs[start:]:
                facts = _extract_facts(msg.get("content", ""))
                for fact in facts:
                    if len(s["long_term"]) >= MAX_LONG_TERM:
                        break
                    mid = "lm%08x" % int(s["next_seq"])
                    s["next_seq"] += 1
                    s["long_term"][mid] = {
                        "id": mid, "text": fact["content"],
                        "owner": sess.get("owner", "default"),
                        "session": sess.get("session_id", "session"),
                        "memory_type": _memory_type(fact["content"]),
                        "tokens": _tokens(fact["content"]),
                        "expires": fact.get("expires"),
                        "created": time.time(), "updated": time.time(),
                        "source": "extraction",
                    }
                    created += 1
            sess["extracted_upto"] = len(msgs)
        _save(s)
        _audit("extract", {"keys": len(keys), "created": created})
        return {"ok": True, "sessions": len(keys), "created": created}

    def schedule_extraction(self, owner: str = "", session_id: str = "") -> Dict[str, Any]:
        s = _load()
        key = self.session_key(owner, session_id) if session_id else ""
        jid = "j%08x" % int(s["next_seq"])
        s["next_seq"] += 1
        s["queue"].append({"id": jid, "key": key, "op": "extract",
                           "ts": time.time()})
        _save(s)
        return {"ok": True, "job": jid, "queued": len(s["queue"])}

    def drain(self, limit: int = 50) -> Dict[str, Any]:
        s = _load()
        jobs = s["queue"][:max(1, min(int(limit), 200))]
        done = 0
        for job in jobs:
            try:
                if job.get("op") == "extract":
                    self.extract(job.get("key", ""))
                done += 1
            except Exception:
                pass
        s = _load()
        s["queue"] = s["queue"][len(jobs):]
        _save(s)
        _audit("drain", {"ran": len(jobs), "done": done})
        return {"ok": True, "ran": len(jobs), "done": done,
                "remaining": len(s["queue"])}

    # -- long-term tier -------------------------------------------------
    def create_long_term_memory(self, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        s = _load()
        created = []
        for item in items:
            text = str(item.get("text", "")).strip()
            if len(text) < 3 or len(s["long_term"]) >= MAX_LONG_TERM:
                continue
            mid = "lm%08x" % int(s["next_seq"])
            s["next_seq"] += 1
            mtype = str(item.get("memory_type", "fact")).casefold()
            if mtype not in MEMORY_TYPES:
                mtype = "fact"
            s["long_term"][mid] = {
                "id": mid, "text": text, "owner": _slug(item.get("user_id", "default")),
                "session": "", "memory_type": mtype, "tokens": _tokens(text),
                "expires": None, "created": time.time(), "updated": time.time(),
                "source": item.get("source", "manual"),
                "metadata": dict(item.get("metadata", {})),
            }
            created.append(mid)
        _save(s)
        _audit("create_long_term_memory", {"created": len(created)})
        return {"ok": True, "created": len(created), "ids": created}

    def search_long_term_memory(self, text: str, user_id: str = "",
                                limit: int = 5, memory_type: str = "",
                                metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        from brain.langmem_memory import _score_rows
        s = _load()
        owner = _slug(user_id) if user_id else ""
        rows = [dict(m) for m in s["long_term"].values()
                if (not owner or m.get("owner") == owner)
                and (not memory_type or m.get("memory_type") == memory_type)]
        if metadata:
            rows = [r for r in rows
                    if all(r.get("metadata", {}).get(k) == v
                           for k, v in metadata.items())]
        return _score_rows(text, rows)[:max(1, min(int(limit), 50))]

    def recall(self, question: str, owner: str = "",
               limit: int = 5) -> RecallResult:
        rows = self.search_long_term_memory(question, owner, limit)
        return RecallResult(rows, question)

    def update(self, mid: str, text: str) -> Dict[str, Any]:
        s = _load()
        m = s["long_term"].get(str(mid))
        if not m:
            return {"ok": False, "error": "unknown memory id"}
        t = str(text or "").strip()
        if len(t) < 3:
            return {"ok": False, "error": "text too short"}
        m["text"] = t
        m["tokens"] = _tokens(t)
        m["memory_type"] = _memory_type(t)
        m["updated"] = time.time()
        _save(s)
        _audit("update", {"id": mid})
        return {"ok": True, "id": mid}

    def delete(self, mid: str, confirm: str = "") -> Dict[str, Any]:
        s = _load()
        if str(mid) not in s["long_term"]:
            return {"ok": False, "error": "unknown memory id"}
        if str(confirm).casefold() not in ("yes", "confirm", "haan"):
            return {"ok": False, "dry_run": True, "id": mid,
                    "hint": 'confirm="yes" se delete karein'}
        s["long_term"].pop(str(mid), None)
        _save(s)
        _audit("delete", {"id": mid}, "long-term memory removed")
        return {"ok": True, "id": mid, "deleted": True}

    def clear_session(self, owner: str, session_id: str) -> Dict[str, Any]:
        s = _load()
        key = self.session_key(owner, session_id)
        sess = s["sessions"].pop(key, None)
        s["queue"] = [j for j in s["queue"] if j.get("key") != key]
        _save(s)
        _audit("clear_session", {"key": key})
        return {"ok": bool(sess), "key": key,
                "cleared": len(sess.get("messages", [])) if sess else 0}

    def sessions(self, owner: str = "") -> List[Dict[str, Any]]:
        s = _load()
        uid = _slug(owner) if owner else ""
        return [{k: v for k, v in sess.items() if k != "messages"}
                for key, sess in s["sessions"].items()
                if not uid or sess.get("owner") == uid]

    def stats(self) -> Dict[str, Any]:
        s = _load()
        types: Dict[str, int] = {}
        for m in s["long_term"].values():
            t = m.get("memory_type", "fact")
            types[t] = types.get(t, 0) + 1
        return {"version": VERSION, "license": LICENSE, "source": SOURCE,
                "sessions": len(s["sessions"]),
                "session_messages": sum(len(x.get("messages", []))
                                        for x in s["sessions"].values()),
                "long_term": len(s["long_term"]), "queued": len(s["queue"]),
                "memory_types": types, "state": str(state_path())}


def check_view() -> str:
    g = AgentMemoryServer().stats()
    return (f"🧠 AGENT MEMORY {VERSION} [{LICENSE}]\n"
            f"   sessions={g['sessions']} msgs={g['session_messages']} "
            f"long_term={g['long_term']} queued={g['queued']}\n"
            f"   types={g['memory_types']}\n   state={g['state']}\n   {_USAGE}")


def audit_tail(n: int = 20) -> List[str]:
    try:
        return audit_path().read_text(encoding="utf-8").splitlines()[-max(1, min(int(n), 100)):]
    except Exception:
        return []


def tool_agent_memory(op: str = "check", text: str = "", owner: str = "default",
                      session_id: str = "session", limit: int = 5,
                      memory_id: str = "", memory_type: str = "",
                      confirm: str = "") -> str:
    """Registry tool `agent_memory` — never raises."""
    o = str(op or "check").strip().casefold()
    try:
        srv = AgentMemoryServer()
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(srv.stats(), indent=2, ensure_ascii=False)
        if o == "sessions":
            return json.dumps(srv.sessions(owner), indent=2, ensure_ascii=False)
        if o == "messages":
            return json.dumps(srv.conversation(owner, session_id).messages(limit),
                              indent=2, ensure_ascii=False)[:8000]
        if o in ("say", "add_message"):
            r = srv.conversation(owner, session_id).user(text)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "extract":
            return "✅ " + json.dumps(srv.extract(), ensure_ascii=False)
        if o == "drain":
            return "✅ " + json.dumps(srv.drain(limit), ensure_ascii=False)
        if o == "add":
            r = srv.create_long_term_memory([{"text": text,
                                               "user_id": owner,
                                               "memory_type": memory_type or "fact"}])
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o in ("search", "recall"):
            rows = srv.search_long_term_memory(text, owner, limit, memory_type)
            if not rows:
                return "🧠 memory: koi match nahi"
            return "\n".join(f"  • [{r['id'][:12]}|{r['memory_type']}|{r['score']}] "
                             f"{r['text'][:140]}" for r in rows)
        if o == "recall_prompt":
            result = srv.recall(text, owner, limit)
            return result.as_prompt() or "🧠 recall: khaali"
        if o == "update":
            r = srv.update(memory_id, text)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "forget":
            return json.dumps(srv.delete(memory_id, confirm), indent=2, ensure_ascii=False)
        if o == "clear_session":
            return "✅ " + json.dumps(srv.clear_session(owner, session_id), ensure_ascii=False)
        if o == "audit":
            rows = audit_tail(limit)
            return "\n".join(rows) if rows else "🧠 audit: khaali"
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ agent_memory %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_agent_memory_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=5)
    if not parts or parts[0].casefold() != "agentmem":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    more = parts[4].strip() if len(parts) > 4 else ""
    last = parts[5].strip() if len(parts) > 5 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_agent_memory("stats")
    if sub == "sessions":
        return tool_agent_memory("sessions", owner=rest or "")
    if sub == "messages":
        return tool_agent_memory("messages", owner=rest or "default",
                                 session_id=extra or "session")
    if sub == "say":
        content = " ".join(x for x in (more, last) if x)
        return tool_agent_memory("say", text=content, owner=rest,
                                 session_id=extra or "session")
    if sub == "extract":
        return tool_agent_memory("extract")
    if sub == "drain":
        return tool_agent_memory("drain", limit=int(rest) if rest.isdigit() else 50)
    if sub == "add":
        return tool_agent_memory("add", text=extra, owner=rest,
                                 memory_type=more or "fact")
    if sub == "search":
        return tool_agent_memory("search", text=rest, owner=extra or "",
                                 limit=int(more) if more.isdigit() else 5)
    if sub == "recall":
        return tool_agent_memory("recall_prompt", text=rest, owner=extra or "")
    if sub == "update":
        return tool_agent_memory("update", memory_id=rest, text=extra)
    if sub == "forget":
        return tool_agent_memory("forget", memory_id=rest,
                                 confirm=os.environ.get("OKTIMAS_CONFIRM", ""))
    if sub == "clear_session":
        return tool_agent_memory("clear_session", owner=rest,
                                 session_id=extra or "session")
    if sub == "audit":
        return tool_agent_memory("audit", limit=int(rest) if rest.isdigit() else 20)
    return "❌ " + _USAGE
