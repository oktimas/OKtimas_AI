"""Honeypot log analysis for OKTIMAS — row #454 Cowrie (and T-Pot-compatible exports).

Defensive analysis only: Cowrie JSON-lines logs parse karke attacker IPs,
login attempts, commands aur sessions summarise karta hai. Koi network connect
nahi — sirf provided log data par kaam.

Cowrie log facts (JSON lines, ``eventid`` field):
* ``cowrie.session.connect`` / ``cowrie.session.closed``
* ``cowrie.login.success`` / ``cowrie.login.failed``
* ``cowrie.command.input`` / ``cowrie.command.failed``
* ``cowrie.client.version`` / ``cowrie.client.kex``
Common fields: ``src_ip``, ``username``, ``password`` (present but masked in output),
``input`` (command), ``session``, ``timestamp``.

Also works on T-Pot's aggregated Cowrie exports (same JSON-lines format).

Safety
------
* Import never blocked; pure Python.
* Passwords log se kabhi output mein nahi jate (masked).
"""

from __future__ import annotations

import json
import logging
import os
from collections import Counter
from typing import Any, Iterable, Mapping

_logger = logging.getLogger("oktimas.honeypot")


def is_honeypot_available() -> bool:
    return True


def _iter_events(source: Any) -> list[dict[str, Any]]:
    """Accept list of dicts, JSON string, or path to a JSON-lines file."""
    if isinstance(source, Mapping):
        return [dict(source)]
    if isinstance(source, list):
        return [dict(e) for e in source if isinstance(e, Mapping)]
    text = str(source or "")
    if os.path.isfile(text):
        try:
            with open(text, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except Exception:
            return []
    events: list[dict[str, Any]] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if isinstance(obj, Mapping):
            events.append(dict(obj))
    return events


def cowrie_summarize(source: Any) -> dict[str, Any]:
    """Summarise Cowrie JSON-lines events: counts, top IPs, sessions."""
    events = _iter_events(source)
    by_event: Counter = Counter()
    by_ip: Counter = Counter()
    sessions: set[str] = set()
    for ev in events:
        eid = str(ev.get("eventid") or ev.get("event") or "unknown")
        by_event[eid] += 1
        ip = str(ev.get("src_ip") or ev.get("srcIp") or "").strip()
        if ip:
            by_ip[ip] += 1
        sess = str(ev.get("session") or "").strip()
        if sess:
            sessions.add(sess)
    return {"ok": True, "total_events": len(events),
            "event_counts": dict(by_event),
            "sessions": len(sessions),
            "top_ips": [{"ip": ip, "count": n} for ip, n in by_ip.most_common(10)]}


def cowrie_login_attempts(source: Any, limit: int = 50) -> dict[str, Any]:
    """Login attempts (success + failed); passwords are masked (never returned)."""
    events = _iter_events(source)
    rows = []
    for ev in events:
        eid = str(ev.get("eventid") or "")
        if eid not in ("cowrie.login.failed", "cowrie.login.success"):
            continue
        rows.append({"event": eid,
                     "src_ip": str(ev.get("src_ip") or ""),
                     "username": str(ev.get("username") or ""),
                     "password_present": bool(ev.get("password")),
                     "session": str(ev.get("session") or ""),
                     "timestamp": str(ev.get("timestamp") or "")})
    rows = rows[: int(limit or 50)]
    return {"ok": True, "count": len(rows), "attempts": rows}


def cowrie_commands(source: Any, limit: int = 100) -> dict[str, Any]:
    """Commands executed on the honeypot (cowrie.command.input)."""
    events = _iter_events(source)
    rows = []
    for ev in events:
        eid = str(ev.get("eventid") or "")
        if eid != "cowrie.command.input":
            continue
        rows.append({"src_ip": str(ev.get("src_ip") or ""),
                     "session": str(ev.get("session") or ""),
                     "command": str(ev.get("input") or "")[:500],
                     "timestamp": str(ev.get("timestamp") or "")})
    rows = rows[: int(limit or 100)]
    return {"ok": True, "count": len(rows), "commands": rows}


def cowrie_top_commands(source: Any, limit: int = 15) -> dict[str, Any]:
    events = _iter_events(source)
    counter: Counter = Counter()
    for ev in events:
        if str(ev.get("eventid") or "") == "cowrie.command.input":
            cmd = str(ev.get("input") or "").strip()
            if cmd:
                counter[cmd[:120]] += 1
    return {"ok": True, "top_commands": [{"command": c, "count": n}
                                         for c, n in counter.most_common(int(limit or 15))]}


def cowrie_iocs(source: Any) -> dict[str, Any]:
    """Extract unique source IPs + usernames used (defensive IOC list)."""
    events = _iter_events(source)
    ips: set[str] = set()
    users: set[str] = set()
    for ev in events:
        ip = str(ev.get("src_ip") or "").strip()
        if ip:
            ips.add(ip)
        user = str(ev.get("username") or "").strip()
        if user:
            users.add(user)
    return {"ok": True, "ips": sorted(ips), "usernames": sorted(users)[:100]}


def honeypot_get_info() -> dict[str, Any]:
    return {
        "name": "Honeypot log analysis (Cowrie / T-Pot JSON-lines; defensive)",
        "repos": {"cowrie": "https://github.com/cowrie/cowrie",
                  "tpot": "https://github.com/telekom-security/tpotce"},
        "license": "clean-room offline analyzer (no upstream code copied)",
        "available": True,
        "note": "Passwords are never returned (only password_present flag).",
        "capabilities": [
            "is_honeypot_available",
            "cowrie_summarize",
            "cowrie_login_attempts",
            "cowrie_commands",
            "cowrie_top_commands",
            "cowrie_iocs",
        ],
    }


__all__ = [
    "is_honeypot_available",
    "cowrie_summarize",
    "cowrie_login_attempts",
    "cowrie_commands",
    "cowrie_top_commands",
    "cowrie_iocs",
    "honeypot_get_info",
]
