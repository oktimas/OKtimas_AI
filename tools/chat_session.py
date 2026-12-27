#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Chat Session — conversation history with list/delete controls.

House style (task_board.py jaisa):
- JSON storage with atomic writes (temp + replace)
- Safe IDs (8 hex chars) — path traversal / injection reject
- Strict validation: text length capped, roles limited
- Never-raises `chat_session_command` for MasterBrain routing
- Delete/clear super_guard audit-log mein record hote hain

Commands:
    chat list                 — sessions ki list
    chat new                  — nayi session shuru
    chat show <id>            — ek session ki poori history
    chat rename <id> | <title>
    chat delete <id>          — ek session delete
    chat clear confirm        — SAB history delete (confirm zaroori)
    chat help
"""
import json
import os
import re
import tempfile
import uuid
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAT_FILE = os.environ.get(
    "OKTIMAS_CHAT_FILE",
    os.path.join(BASE_DIR, "brain", "chat_history.json"))

_ID_RE = re.compile(r"^[0-9a-f]{8}$")
VALID_ROLES = ("user", "assistant", "system")
MAX_TEXT = 4000
MAX_TITLE = 80
MAX_SESSIONS = 200          # history bound (purane sab se pehle trim)


def _load():
    if not os.path.isfile(CHAT_FILE):
        return []
    try:
        with open(CHAT_FILE, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError, ValueError):
        return []


def _save(sessions):
    """Atomic write: temp file + os.replace. May raise OSError."""
    os.makedirs(os.path.dirname(CHAT_FILE) or ".", exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix="chat_", suffix=".json",
                               dir=os.path.dirname(CHAT_FILE) or ".")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(sessions, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, CHAT_FILE)
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def _audit(tool, arguments, status, risk, detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(os.path.join(BASE_DIR, "brain", "audit_log.jsonl"),
                 "oktimas").record(tool=tool, arguments=arguments,
                                   decision=status, status=status,
                                   risk=risk, detail=detail[:200])
    except Exception:
        pass  # audit fail hona chat ko rokta nahi (honest log best-effort)


def _new_session(title=""):
    sid = uuid.uuid4().hex[:8]
    now = datetime.now().isoformat(timespec="seconds")
    return {"id": sid, "title": str(title or "Chat")[:MAX_TITLE],
            "created": now, "updated": now, "turns": []}


def _clean(text):
    return str(text or "")[:MAX_TEXT]


def list_sessions():
    return [{"id": s["id"], "title": s["title"],
             "updated": s["updated"], "turns": len(s["turns"])}
            for s in _load()]


def get_session(sid):
    if not _ID_RE.match(str(sid or "")):
        return None
    for s in _load():
        if s["id"] == sid:
            return s
    return None


def _save_session(updated):
    """Ek session update karke file wapas likho (in-place replace)."""
    sessions = _load()
    out = []
    for s in sessions:
        if s["id"] == updated["id"]:
            out.append(updated)
        else:
            out.append(s)
    _save(out)


def add_turn(sid, role, text):
    """Turn add karo. Sid ho ya na ho — session mil jaye/naya ban jaye."""
    if role not in VALID_ROLES:
        return {"ok": False, "error": "role invalid"}
    text = _clean(text)
    if not text.strip():
        return {"ok": False, "error": "khali text"}
    sessions = _load()
    target = None
    for s in sessions:
        if s["id"] == sid:
            target = s
            break
    if target is None:
        if sid and not _ID_RE.match(str(sid)):
            return {"ok": False, "error": "id invalid"}
        target = _new_session(_clean(
            text[:40]) if role == "user" else "Chat")
        sessions.append(target)
        if role == "user":
            target["turns"] = []  # pehla user turn neeche add hoga
    # bound: sab se purani session trim (MAX_SESSIONS)
    sessions.sort(key=lambda s: s.get("updated", ""))
    while len(sessions) > MAX_SESSIONS:
        sessions.pop(0)
    if all(s["id"] != target["id"] for s in sessions):
        sessions.append(target)
    target["turns"].append({"role": role, "text": text,
                            "ts": datetime.now().isoformat(
                                timespec="seconds")})
    target["updated"] = datetime.now().isoformat(timespec="seconds")
    _save(sessions)
    return {"ok": True, "session_id": target["id"],
            "turns": len(target["turns"])}


def rename_session(sid, title):
    s = get_session(sid)
    if not s:
        return {"ok": False, "error": "session nahi mila"}
    title = _clean(title).strip()[:MAX_TITLE]
    if not title:
        return {"ok": False, "error": "khali title"}
    s["title"] = title
    s["updated"] = datetime.now().isoformat(timespec="seconds")
    _save_session(s)
    return {"ok": True, "id": sid, "title": title}


def delete_session(sid):
    if not _ID_RE.match(str(sid or "")):
        return {"ok": False, "error": "id invalid"}
    sessions = _load()
    keep = [s for s in sessions if s["id"] != sid]
    if len(keep) == len(sessions):
        return {"ok": False, "error": "session nahi mila"}
    _save(keep)
    _audit("chat_session.delete", sid, "done", "tier2",
           "chat session deleted: %s" % sid)
    return {"ok": True, "deleted": sid}


def clear_sessions(confirm=""):
    if str(confirm).strip().lower() not in ("confirm", "haan", "yes"):
        return {"ok": False, "error": "confirmation chahiye: "
                                      "chat clear confirm"}
    n = len(_load())
    _save([])
    _audit("chat_session.clear", "all", "done", "tier2",
           "%d sessions cleared" % n)
    return {"ok": True, "cleared": n}


# ------------------------------------------------- MasterBrain routing
def chat_session_command(text):
    """`chat ...` commands route karo. Returns string ya None."""
    if not isinstance(text, str):
        return None
    raw = text.strip()
    m = re.match(r"^chat\b\s*(.*)$", raw, re.IGNORECASE)
    if not m:
        return None
    rest = m.group(1).strip()
    parts = rest.split("|") if "|" in rest else rest.split(None, 1)
    parts = [p.strip() for p in parts]
    sub = (parts[0].lower() if parts and parts[0] else "help")

    if sub in ("help", ""):
        return ("Chat session commands (chat help): chat list | "
                "chat new | chat show <id> | chat rename <id> | "
                "<title> | chat delete <id> | chat clear confirm")
    if sub == "list":
        sess = list_sessions()
        if not sess:
            return "Koi chat session nahi — normal baat karte hi naya ban jata hai."
        lines = ["%s  %s  (%d turns, %s)" % (
            s["id"], s["title"][:40], s["turns"], s["updated"])
            for s in sess[:20]]
        return "Chat sessions:\n" + "\n".join(lines)
    if sub == "new":
        s = _new_session("Chat")
        sessions = _load()
        sessions.append(s)
        _save(sessions)
        return "✅ Nayi chat session: %s" % s["id"]
    if sub == "show":
        s = get_session(parts[1] if len(parts) > 1 else "")
        if not s:
            return "❌ Session nahi mila (id 8-hex hona chahiye)."
        lines = ["[%s] %s" % (t["role"], t["text"][:200])
                 for t in s["turns"][:50]]
        return "Session %s (%s):\n" % (s["id"], s["title"]) + \
            ("\n".join(lines) if lines else "(khali)")
    if sub == "rename":
        if len(parts) < 2:
            return "Format: chat rename <id> | <naya title>"
        r = rename_session(parts[0], parts[1])
        return ("✅ Rename: %s" % r["title"] if r["ok"]
                else "❌ %s" % r["error"])
    if sub == "delete":
        r = delete_session(parts[1] if len(parts) > 1 else "")
        return ("✅ Session delete: %s" % r["deleted"] if r["ok"]
                else "❌ %s" % r["error"])
    if sub == "clear":
        r = clear_sessions(parts[1] if len(parts) > 1 else "")
        return ("✅ Sab chat history clear (%d sessions)" % r["cleared"]
                if r["ok"] else "❌ %s" % r["error"])
    return "Chat: samajh nahi aya — 'chat help' dekho."


def tool_chat_session(text=None):
    """Never-raises tool wrapper."""
    try:
        return chat_session_command(text)
    except Exception as e:                     # noqa: BLE001
        try:
            return "chat-session error: %s" % str(e)[:120]
        except Exception:
            return "chat-session error"
