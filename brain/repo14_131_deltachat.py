# -*- coding: utf-8 -*-
"""DeltaChat Desktop — Batch 14, repo #131 (deltachat/deltachat-desktop).

Upstream: https://github.com/deltachat/deltachat-desktop · License: **GPL-3.0**
(audit `brain/data/batch14_license_check.jsonl`: `LICENSE@main`).
GPL-3.0 => clean-room: koi upstream code copy nahi. Ye adapter sirf **user ki
apni** local DeltaChat database **read-only** kholta hai (`mode=ro`).

Integration style: **local sqlite, read-only**. DeltaChat core apna data
`<config>/DeltaChat/accounts/<id>/dc.db` me rakhta hai. Schema version ke sath
badalta hai, is liye adapter **guess nahi karta**: pehle `schema` (tables +
columns) deta hai, phir known tables (`chats`, `msgs`) milein to counts + recent
messages deta hai; warna saaf error ke sath asli schema wapas karta hai.

Network: zero. Koi message bhejna/parhna remotely nahi — sirf local file.
"""
import os
import sqlite3

from brain.repo_local_engine import (check_path, first_existing, local_plan,
                                     local_tools, probe)

REPO = "https://github.com/deltachat/deltachat-desktop"
LICENSE = "GPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/deltachat__deltachat-desktop"

CONFIG_ROOTS = [
    os.path.join(os.environ.get("APPDATA", ""), "DeltaChat"),
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "DeltaChat"),
    os.path.expanduser("~/.config/DeltaChat"),
    os.path.expanduser("~/.local/share/DeltaChat"),
]


def _account_dbs(spec=None):
    """accounts/*/dc.db files (bounded listing)."""
    found = []
    for root in CONFIG_ROOTS:
        base = os.path.join(root, "accounts")
        if not os.path.isdir(base):
            continue
        try:
            names = os.listdir(base)[:50]
        except OSError:
            continue
        for name in names:
            db = os.path.join(base, name, "dc.db")
            if os.path.isfile(db):
                found.append(db)
    return found


def _connect(path):
    uri = "file:%s?mode=ro" % path.replace("\\", "/")
    return sqlite3.connect(uri, uri=True, timeout=5)


def _schema(spec=None, path="", **kw):
    dbs = [path] if path else _account_dbs(spec)
    if not dbs:
        return {"ok": False, "reason": "not_found",
                "looked_at": probe([os.path.join(r, "accounts")
                                    for r in CONFIG_ROOTS], spec),
                "note": "DeltaChat desktop app chala kar kam az kam ek account "
                        "banaya ho, phir dc.db milega."}
    target = dbs[0]
    chk = check_path(target, spec)
    if not chk["ok"]:
        return {"ok": False, "error": chk["reason"]}
    try:
        con = _connect(chk["path"])
        try:
            tables = [r[0] for r in con.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
            cols = {t: [r[1] for r in con.execute("PRAGMA table_info(%s)" % t)]
                    for t in tables}
        finally:
            con.close()
    except sqlite3.Error as exc:
        return {"ok": False, "error": "sqlite: %s" % exc, "path": chk["path"]}
    return {"ok": True, "path": chk["path"], "accounts_found": len(dbs),
            "tables": tables, "columns": cols}


def _summary(spec=None, path="", recent=10, **kw):
    got = _schema(spec, path=path)
    if not got.get("ok"):
        return got
    cols = got["columns"]
    out = {"ok": True, "path": got["path"], "accounts_found": got["accounts_found"]}
    try:
        con = _connect(got["path"])
        try:
            for table in ("chats", "msgs", "contacts"):
                if table in cols:
                    out["%s_count" % table] = con.execute(
                        "SELECT COUNT(*) FROM %s" % table).fetchone()[0]
            if "msgs" in cols:
                mcols = cols["msgs"]
                text_col = next((c for c in mcols if c.lower() in
                                 ("text", "message", "body")), None)
                time_col = next((c for c in mcols if "timestamp" in c.lower()
                                 or c.lower() == "date"), None)
                from_col = next((c for c in mcols if "from" in c.lower()), None)
                order = time_col or "rowid"
                select = ", ".join(c for c in (text_col, time_col, from_col) if c)
                rows = con.execute(
                    "SELECT %s FROM msgs ORDER BY %s DESC LIMIT ?"
                    % (select or "*", order), (max(1, min(int(recent), 50)),)
                ).fetchall()
                out["recent_messages"] = [
                    {"text": (str(r[0])[:80] if text_col else ""),
                     "timestamp": (r[1] if time_col and len(r) > 1 else None),
                     "from": (r[2] if from_col and len(r) > 2 else None)}
                    for r in rows]
        finally:
            con.close()
    except sqlite3.Error as exc:
        return {"ok": False, "error": "sqlite: %s" % exc, "path": got["path"]}
    return out


SERVICE = {
    "name": "deltachat",
    "kind": "local",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://delta.chat/en/help",
    "auth": "none",
    "base_url": "file://" + (CONFIG_ROOTS[0] or os.path.expanduser("~")),
    "data_paths": [os.path.join(r, "accounts") for r in CONFIG_ROOTS],
    "operations": {
        "probe": {"kind": "probe", "write": False,
                  "desc": "DeltaChat accounts/dc.db dhoondo."},
        "schema": {"kind": "read_sqlite", "write": False,
                   "desc": "dc.db tables + columns (guess nahi)."},
        "summary": {"kind": "read_sqlite", "write": False,
                    "desc": "chats/msgs counts + recent messages (read-only)."},
    },
    "_handlers": {
        "probe": lambda spec=None, **kw: {"ok": bool(_account_dbs(spec)),
                                          "accounts": _account_dbs(spec)[:5],
                                          "candidates": probe(
                                              [os.path.join(r, "accounts")
                                               for r in CONFIG_ROOTS], spec)},
        "schema": _schema,
        "summary": _summary,
    },
}


def info():
    return {"number": 131, "name": "DeltaChat Desktop", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "local",
            "auth": "none", "base_url": SERVICE["base_url"],
            "docs": SERVICE["docs"], "data_paths": SERVICE["data_paths"],
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False,
            "gpl_note": "GPL-3.0 upstream: koi code copy nahi; user ki local "
                        "dc.db read-only (mode=ro) khulti hai",
            "how": "sqlite read-only: schema detection + chats/msgs summary"}


def plan():
    return local_plan(SERVICE)


def request_plan(action, **kwargs):
    from brain.repo_local_engine import dry_run
    return dry_run(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    from brain.repo_local_engine import call_approved
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = local_tools("deltachat", SERVICE, info=info)
