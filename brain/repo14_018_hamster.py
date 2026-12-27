# -*- coding: utf-8 -*-
"""Hamster — Batch 14, repo #18 (projecthamster/hamster).

Upstream: https://github.com/projecthamster/hamster · License: **GPL-3.0**
(probed 2026-12-10: raw LICENSE title = "GNU GENERAL PUBLIC LICENSE Version 3").
GPL-3.0 => clean-room: koi upstream code copy nahi; sirf user ki apni sqlite
file read-only khulti hai (`mode=ro`) — likhna is adapter me bilkul nahi.

Integration style: **local sqlite, read-only**. Hamster apna data sqlite me
rakhta hai. Schema version ke sath badla hai, is liye adapter **guess nahi
karta**: pehle tables/columns deta hai (`schema`), phir jahan known columns
milein (`fact` + `activity`) wahan totals nikalta hai; warna saaf error ke sath
asli schema wapas karta hai.

Network zero.
"""
import os
import sqlite3

from brain.repo_local_engine import (check_path, first_existing, local_plan,
                                     local_tools, probe)

REPO = "https://github.com/projecthamster/hamster"
LICENSE = "GPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/projecthamster__hamster"

DB_CANDIDATES = [
    os.path.expanduser("~/.local/share/hamster/hamster.db"),
    os.path.expanduser("~/.hamster/hamster.db"),
    os.path.join(os.environ.get("APPDATA", ""), "hamster", "hamster.db"),
    os.path.expanduser("~/.local/share/hamster-applet/hamster.db"),
]


def _find(spec=None):
    return first_existing(DB_CANDIDATES, spec)


def _connect(path):
    """Read-only connection — likhne ka koi rasta nahi."""
    uri = "file:%s?mode=ro" % path.replace("\\", "/")
    return sqlite3.connect(uri, uri=True, timeout=5)


def _schema(spec=None, path="", **kw):
    target = path or (_find(spec).get("path") or "")
    if not target:
        return {"ok": False, "reason": "not_found",
                "looked_at": probe(DB_CANDIDATES, spec)}
    chk = check_path(target, spec)
    if not chk["ok"]:
        return {"ok": False, "error": chk["reason"]}
    try:
        con = _connect(chk["path"])
        try:
            tables = [r[0] for r in con.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
            cols = {}
            for table in tables:
                cols[table] = [r[1] for r in con.execute(
                    "PRAGMA table_info(%s)" % table)]
        finally:
            con.close()
    except sqlite3.Error as exc:
        return {"ok": False, "error": "sqlite: %s" % exc, "path": chk["path"]}
    return {"ok": True, "path": chk["path"], "tables": tables, "columns": cols}


def _seconds(value):
    """Hamster timestamps epoch (int/float) ya ISO string ho sakte hain."""
    import datetime
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    try:
        return float(text)
    except ValueError:
        pass
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.datetime.strptime(text[:19], fmt).timestamp()
        except ValueError:
            continue
    try:
        return datetime.datetime.fromisoformat(text).timestamp()
    except ValueError:
        return None


def _summary(spec=None, path="", limit=10, **kw):
    got = _schema(spec, path=path)
    if not got.get("ok"):
        return got
    cols = got["columns"]
    if "fact" not in cols or "activity" not in cols:
        return {"ok": False,
                "error": "is schema me 'fact'/'activity' nahi mile — "
                         "adapter guess nahi karta",
                "tables": got["tables"], "columns": cols}
    fact_cols = cols["fact"]
    act_cols = cols["activity"]
    start_col = next((c for c in fact_cols if "start" in c.lower()), None)
    end_col = next((c for c in fact_cols if "end" in c.lower()), None)
    act_fk = next((c for c in fact_cols if c.lower() in ("activity_id", "activity")), None)
    act_pk = "id" if "id" in act_cols else act_cols[0]
    name_col = next((c for c in act_cols if "name" in c.lower()), None)
    if not (start_col and act_fk and name_col):
        return {"ok": False, "error": "known columns nahi mile (start/activity/name)",
                "columns": cols}
    sql = ("SELECT a.%s AS name, f.%s AS start_time, %s AS end_time "
           "FROM fact f JOIN activity a ON a.%s = f.%s"
           % (name_col, start_col, ("f." + end_col) if end_col else "NULL",
              act_pk, act_fk))
    try:
        con = _connect(got["path"])
        try:
            rows = list(con.execute(sql))
        finally:
            con.close()
    except sqlite3.Error as exc:
        return {"ok": False, "error": "sqlite: %s" % exc, "sql": sql}
    per_activity, total, open_rows, unparsed = {}, 0.0, 0, 0
    for name, start, end in rows:
        s = _seconds(start)
        e = _seconds(end) if end is not None else None
        if s is None:
            unparsed += 1
            continue
        if e is None:
            open_rows += 1
            continue
        if e < s:
            unparsed += 1
            continue
        dur = e - s
        total += dur
        key = name or "(untitled)"
        per_activity[key] = per_activity.get(key, 0.0) + dur
    ranked = sorted(per_activity.items(), key=lambda kv: -kv[1])[:max(1, int(limit))]
    return {"ok": True, "path": got["path"], "rows": len(rows),
            "open_rows": open_rows, "unparsed_rows": unparsed,
            "total_hours": round(total / 3600.0, 2),
            "activities": [{"activity": k, "hours": round(v / 3600.0, 2)}
                           for k, v in ranked]}


SERVICE = {
    "name": "hamster",
    "kind": "local",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://github.com/projecthamster/hamster#readme",
    "auth": "none",
    "base_url": "file://" + os.path.expanduser("~/.local/share/hamster"),
    "data_paths": DB_CANDIDATES,
    "operations": {
        "probe": {"kind": "probe", "write": False,
                  "desc": "hamster.db dhoondo (read-only)."},
        "schema": {"kind": "read_sqlite", "write": False,
                   "desc": "Tables + columns — guess nahi, asli schema."},
        "summary": {"kind": "read_sqlite", "write": False,
                    "desc": "fact+activity join -> activity wise hours."},
    },
    "_handlers": {
        "probe": lambda spec=None, **kw: {"ok": bool(_find(spec).get("exists")),
                                          "candidates": probe(DB_CANDIDATES, spec)},
        "schema": _schema,
        "summary": _summary,
    },
}


def info():
    return {"number": 18, "name": "Hamster", "repo": REPO, "license": LICENSE,
            "clone_path": CLONE_PATH, "kind": "local", "auth": "none",
            "base_url": SERVICE["base_url"], "docs": SERVICE["docs"],
            "data_paths": DB_CANDIDATES, "approval_required": True,
            "no_implicit_network": True, "upstream_code_copied": False,
            "gpl_note": "GPL-3.0 upstream: koi code copy nahi; user ki sqlite "
                        "file read-only (mode=ro) khulti hai",
            "how": "sqlite read-only: schema detection + activity-wise summary"}


def plan():
    return local_plan(SERVICE)


def request_plan(action, **kwargs):
    from brain.repo_local_engine import dry_run
    return dry_run(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    from brain.repo_local_engine import call_approved
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = local_tools("hamster", SERVICE, info=info)
