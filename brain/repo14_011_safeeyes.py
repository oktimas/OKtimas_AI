# -*- coding: utf-8 -*-
"""Safe Eyes — Batch 14, repo #11 (slgobinath/SafeEyes).

Upstream: https://github.com/slgobinath/SafeEyes · License: **GPL-3.0**
(probed 2026-12-10: raw LICENSE title = "GNU GENERAL PUBLIC LICENSE Version 3").
GPL-3.0 => clean-room: koi code copy nahi, sirf user ke config ka parse.

Integration style: **local**. Safe Eyes apna schedule JSON me rakhta hai
(`~/.config/safeeyes/safeeyes.json`) — `breaks` list me har break ka `time`
(minutes) aur `interval` (minutes) hota hai. Us se OKTIMAS schedule plan karta hai.

Network zero.
"""
import os

from brain.repo_local_engine import (first_existing, local_plan, local_tools,
                                     probe, read_json)

REPO = "https://github.com/slgobinath/SafeEyes"
LICENSE = "GPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/slgobinath__SafeEyes"

CANDIDATES = [
    os.path.expanduser("~/.config/safeeyes/safeeyes.json"),
    os.path.join(os.environ.get("APPDATA", ""), "safeeyes", "safeeyes.json"),
    os.path.expanduser("~/.safeeyes/safeeyes.json"),
]


def _find(spec=None):
    return first_existing(CANDIDATES, spec)


def _read_config(spec=None, path="", **kw):
    target = path or (_find(spec).get("path") or "")
    if not target:
        return {"ok": False, "reason": "not_found",
                "looked_at": probe(CANDIDATES, spec)}
    got = read_json(target, spec)
    if not got.get("ok"):
        return got
    data = got["data"] if isinstance(got["data"], dict) else {}
    breaks = data.get("breaks") if isinstance(data.get("breaks"), list) else []
    rows = []
    for item in breaks:
        if not isinstance(item, dict):
            continue
        rows.append({"name": item.get("name"), "time": item.get("time"),
                     "interval": item.get("interval"),
                     "enabled": item.get("enabled"),
                     "warning": item.get("warning")})
    return {"ok": True, "path": got["path"], "breaks": rows,
            "break_count": len(rows),
            "sections": sorted(data)[:20],
            "strict": data.get("strict"),
            "use_fullscreen_disable": data.get("use_fullscreen_disable")}


def _plan(spec=None, path="", count=6, **kw):
    got = _read_config(spec, path=path)
    if not got.get("ok"):
        return got
    try:
        count = max(1, min(int(count), 50))
    except (TypeError, ValueError):
        count = 6
    rows, clock = [], 0
    active = [b for b in got["breaks"] if b.get("enabled")]
    for i in range(count):
        if not active:
            break
        b = active[i % len(active)]
        try:
            clock += int(b.get("interval") or 0)
        except (TypeError, ValueError):
            continue
        rows.append({"after_minutes": clock, "break": b.get("name"),
                     "duration_minutes": b.get("time")})
    return {"ok": True, "source": got["path"], "active_breaks": len(active),
            "schedule": rows}


SERVICE = {
    "name": "safeeyes",
    "kind": "local",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://github.com/slgobinath/SafeEyes#readme",
    "auth": "none",
    "base_url": "file://" + os.path.expanduser("~"),
    "data_paths": CANDIDATES,
    "operations": {
        "probe": {"kind": "probe", "write": False,
                  "desc": "safeeyes.json dhoondo."},
        "read_config": {"kind": "read_json", "write": False,
                        "desc": "breaks list (time/interval/enabled) padho."},
        "plan": {"kind": "compute", "write": False,
                 "desc": "Next N breaks ka schedule banao."},
    },
    "_handlers": {
        "probe": lambda spec=None, **kw: {"ok": bool(_find(spec).get("exists")),
                                          "candidates": probe(CANDIDATES, spec)},
        "read_config": _read_config,
        "plan": _plan,
    },
}


def info():
    return {"number": 11, "name": "Safe Eyes", "repo": REPO, "license": LICENSE,
            "clone_path": CLONE_PATH, "kind": "local", "auth": "none",
            "base_url": SERVICE["base_url"], "docs": SERVICE["docs"],
            "data_paths": CANDIDATES, "approval_required": True,
            "no_implicit_network": True, "upstream_code_copied": False,
            "gpl_note": "GPL-3.0 upstream: koi code copy nahi, sirf user ka config parse",
            "how": "safeeyes.json parse + schedule compute (read-only)"}


def plan():
    return local_plan(SERVICE)


def request_plan(action, **kwargs):
    from brain.repo_local_engine import dry_run
    return dry_run(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    from brain.repo_local_engine import call_approved
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = local_tools("safeeyes", SERVICE, info=info)
