# -*- coding: utf-8 -*-
"""todo.txt format — one shared parser (used by todo.txt-cli #15, Sleek #16, …).

todo.txt ka format simple text hai, is liye ise ek hi jagah parse karna chahiye
(duplicate code nahi). Koi upstream code copy nahi — format public spec hai:
https://github.com/todotxt/todo.txt

Line grammar (jahan tak spec kehta hai):
    x (A) 2026-12-01 2026-12-05 Task text +project @context due:2026-12-20
    ^  ^   ^           ^          ^          ^         ^
    |  |   creation    completion done        project   context/key:value
    done flag                      (sirf jab x ho)
       priority (A-Z)
"""
from __future__ import annotations

import datetime
import os
import re
from typing import Any, Dict, List

PRIORITY_RX = re.compile(r"^\(([A-Z])\)\s+")
DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PROJECT_RX = re.compile(r"(?:^|\s)\+([^\s+]+)")
CONTEXT_RX = re.compile(r"(?:^|\s)@([^\s@]+)")
KV_RX = re.compile(r"(?:^|\s)([A-Za-z_][A-Za-z0-9_\-]*):([^\s]+)")


def parse_line(line: str, number: int = 0) -> Dict[str, Any]:
    """Ek todo.txt line -> structured dict (galat line bhi chalti hai)."""
    raw = (line or "").rstrip("\r\n")
    text = raw.strip()
    row: Dict[str, Any] = {"line": number, "raw": raw, "done": False,
                           "priority": None, "created": None, "completed": None,
                           "text": text, "projects": [], "contexts": [],
                           "key_values": {}, "due": None}
    if not text:
        row["empty"] = True
        return row
    if text.startswith("x "):
        row["done"] = True
        text = text[2:].strip()
    # priority "x " ke baad bhi aa sakti hai: "x (A) 2011-03-02 ..."
    m = PRIORITY_RX.match(text)
    if m:
        row["priority"] = m.group(1)
        text = text[m.end():]
    parts = text.split()
    if row["done"]:
        # done line me pehla date = completion date, doosra = creation date
        if parts and DATE_RX.match(parts[0]):
            row["completed"] = parts[0]
            text = text[len(parts[0]):].strip()
            parts = text.split()
            if parts and DATE_RX.match(parts[0]):
                row["created"] = parts[0]
                text = text[len(parts[0]):].strip()
    elif parts and DATE_RX.match(parts[0]):
        row["created"] = parts[0]
        text = text[len(parts[0]):].strip()
    row["text"] = text
    row["projects"] = sorted(set(PROJECT_RX.findall(raw)))
    row["contexts"] = sorted(set(CONTEXT_RX.findall(raw)))
    row["key_values"] = dict(KV_RX.findall(raw))
    row["due"] = row["key_values"].get("due")
    return row


def parse_text(text: str) -> List[Dict[str, Any]]:
    rows = []
    for i, line in enumerate((text or "").splitlines(), 1):
        if line.strip():
            rows.append(parse_line(line, i))
    return rows


def summarize(rows: List[Dict[str, Any]], today: str = "") -> Dict[str, Any]:
    """Counts + overdue/due-soon buckets (deterministic, no network)."""
    today = today or datetime.date.today().isoformat()
    open_rows = [r for r in rows if not r.get("done")]
    done = [r for r in rows if r.get("done")]
    overdue, due_today, due_week = [], [], []
    try:
        today_d = datetime.date.fromisoformat(today)
    except ValueError:
        today_d = datetime.date.today()
    for r in open_rows:
        due = r.get("due")
        if not due:
            continue
        try:
            d = datetime.date.fromisoformat(due)
        except ValueError:
            continue
        delta = (d - today_d).days
        if delta < 0:
            overdue.append(r)
        elif delta == 0:
            due_today.append(r)
        elif delta <= 7:
            due_week.append(r)
    projects: Dict[str, int] = {}
    contexts: Dict[str, int] = {}
    by_priority: Dict[str, int] = {}
    for r in open_rows:
        for p in r.get("projects") or []:
            projects[p] = projects.get(p, 0) + 1
        for c in r.get("contexts") or []:
            contexts[c] = contexts.get(c, 0) + 1
        pr = r.get("priority") or "(none)"
        by_priority[pr] = by_priority.get(pr, 0) + 1
    return {"today": today, "total": len(rows), "open": len(open_rows),
            "done": len(done), "overdue": len(overdue),
            "due_today": len(due_today), "due_next_7_days": len(due_week),
            "projects": dict(sorted(projects.items(), key=lambda kv: -kv[1])),
            "contexts": dict(sorted(contexts.items(), key=lambda kv: -kv[1])),
            "by_priority": dict(sorted(by_priority.items())),
            "oldest_overdue": sorted(
                [{"line": r["line"], "due": r.get("due"), "text": r["text"][:70]}
                 for r in overdue], key=lambda r: r.get("due") or "")[:5]}


def build_line(text: str, priority: str = "", project: str = "",
               context: str = "", due: str = "", created: str = "") -> str:
    """Naya todo.txt line banao (spec ke mutabiq order)."""
    parts = []
    if priority:
        parts.append("(%s)" % str(priority).strip().upper()[:1])
    stamp = created or datetime.date.today().isoformat()
    parts.append(stamp)
    parts.append((text or "").strip())
    if project:
        parts.append("+" + str(project).lstrip("+"))
    if context:
        parts.append("@" + str(context).lstrip("@"))
    if due:
        parts.append("due:" + due)
    return " ".join(p for p in parts if p)


def append_line(path: str, line: str) -> None:
    """Append one line to the todo.txt file (caller approval ke baad bulata hai)."""
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(line.rstrip("\n") + "\n")


# --------------------------------------------------------------------------
# Shared adapter helpers — todo.txt-cli (#15), Sleek (#16) aur aage aane wale
# sab todo.txt based repos yahi use karte hain (duplicate code nahi).
# --------------------------------------------------------------------------
DEFAULT_CANDIDATES = [
    os.environ.get("TODO_FILE", "") or "~/todo.txt",
    "~/todo/todo.txt",
    "~/.todo/todo.txt",
    "~/Documents/todo.txt",
]


def candidate_paths(extra=None) -> List[str]:
    out = list(extra or []) + list(DEFAULT_CANDIDATES)
    seen, uniq = set(), []
    for path in out:
        if not path:
            continue
        key = path.lower()
        if key in seen:
            continue
        seen.add(key)
        uniq.append(path)
    return uniq


def _engine():
    from brain import repo_local_engine
    return repo_local_engine


def find_file(candidates) -> Dict[str, Any]:
    le = _engine()
    return le.first_existing(candidates)


def read_file(path: str, candidates, today: str = "") -> Dict[str, Any]:
    """Parse a todo.txt file -> summary + first 50 items (honest errors)."""
    le = _engine()
    if not path:
        found = find_file(candidates)
        if not found.get("exists"):
            return {"ok": False, "reason": "not_found",
                    "looked_at": found.get("looked_at", [])}
        path = found["path"]
    got = le.read_text(path)
    if not got.get("ok"):
        return got
    rows = parse_text(got["text"])
    return {"ok": True, "path": got["path"], "summary": summarize(rows, today=today),
            "items": [{k: r.get(k) for k in ("line", "done", "priority", "created",
                                             "completed", "due", "text",
                                             "projects", "contexts")}
                      for r in rows[:50]]}


def add_item(path: str, candidates, text: str, *, priority: str = "",
             project: str = "", context: str = "", due: str = "") -> Dict[str, Any]:
    """Append a task (caller `approved=True` ke baad hi bulata hai)."""
    le = _engine()
    if not text:
        return {"ok": False, "error": "text required"}
    if not path:
        found = find_file(candidates)
        if not found.get("exists"):
            return {"ok": False,
                    "reason": "not_found: todo.txt path do ya TODO_FILE set karo",
                    "looked_at": found.get("looked_at", [])}
        path = found["path"]
    chk = le.check_path(path)
    if not chk["ok"]:
        return {"ok": False, "error": chk["reason"]}
    line = build_line(text, priority=priority, project=project,
                      context=context, due=due)
    append_line(chk["path"], line)
    return {"ok": True, "path": chk["path"], "line": line}
