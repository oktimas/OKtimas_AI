# -*- coding: utf-8 -*-
"""Timewarrior — Batch 14, repo #13 (GothenburgBitFactory/timewarrior).

Upstream: https://github.com/GothenburgBitFactory/timewarrior · License: **MIT**
(probed 2026-12-10: raw LICENSE = "MIT license").

Integration style: **local + CLI**. Structured surface = `timew export [range]`
(JSON intervals). Ye adapter:
  * data dir + `timew` binary dhoondta hai,
  * `export` (approval-gated) -> intervals -> total tracked time, tags, per-day.
  * `start` / `stop` writes (approval-gated) — Timewarrior ka core verb.

Network zero, koi code copy nahi.
"""
import json
import os

from brain.repo_local_engine import (first_existing, local_plan, local_tools,
                                     probe, run_cli, which)

REPO = "https://github.com/GothenburgBitFactory/timewarrior"
LICENSE = "MIT"
CLONE_PATH = "D:/OKTIMAS_REPOS/GothenburgBitFactory__timewarrior"

DATA_CANDIDATES = [
    os.path.expanduser("~/.timewarrior"),
    os.path.join(os.environ.get("APPDATA", ""), "timewarrior"),
]


def _probe(spec=None, **kw):
    found = first_existing(DATA_CANDIDATES, spec)
    return {"ok": True, "binary": which("timew"), "data": found,
            "candidates": probe(DATA_CANDIDATES, spec)}


def _export(spec=None, range_expr=":all", **kw):
    argv = ["timew", "export"] + ([range_expr] if range_expr else [])
    out = run_cli(argv, approved=True)
    if not out.get("ok"):
        return {"ok": False, "error": out.get("error") or "timew export failed",
                "argv": out.get("argv"), "stderr": (out.get("stderr") or "")[:400]}
    text = (out.get("stdout") or "").strip()
    if not text:
        return {"ok": True, "intervals": 0, "argv": out.get("argv"),
                "note": "export khali hai (is range me koi interval nahi)"}
    try:
        rows = json.loads(text)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "export JSON parse nahi hua: %s" % exc,
                "head": text[:200]}
    if not isinstance(rows, list):
        return {"ok": False, "error": "unexpected export shape"}
    per_day, tags, open_count = {}, set(), 0
    for row in rows:
        if not isinstance(row, dict):
            continue
        tags.update(row.get("tags") or [])
        if "end" not in row:
            open_count += 1
            continue
        start, end = row.get("start") or "", row.get("end") or ""
        day = start[:8]
        per_day[day] = per_day.get(day, 0) + 1
    return {"ok": True, "intervals": len(rows), "open_intervals": open_count,
            "tags": sorted(tags)[:30], "days": dict(sorted(per_day.items())[-7:]),
            "range": range_expr, "argv": out.get("argv")}


def _start(spec=None, tags="", **kw):
    argv = ["timew", "start"] + ([tags] if tags else [])
    out = run_cli(argv, approved=True)
    return {"ok": bool(out.get("ok")), "argv": out.get("argv"),
            "stdout": (out.get("stdout") or "").strip()[:300],
            "error": out.get("error"), "stderr": (out.get("stderr") or "")[:300]}


def _stop(spec=None, **kw):
    out = run_cli(["timew", "stop"], approved=True)
    return {"ok": bool(out.get("ok")), "argv": out.get("argv"),
            "stdout": (out.get("stdout") or "").strip()[:300],
            "error": out.get("error"), "stderr": (out.get("stderr") or "")[:300]}


SERVICE = {
    "name": "timewarrior",
    "kind": "local",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://timewarrior.net/docs/",
    "auth": "none",
    "base_url": "file://" + os.path.expanduser("~/.timewarrior"),
    "data_paths": DATA_CANDIDATES,
    "operations": {
        "probe": {"kind": "probe", "write": False,
                  "desc": "timew binary + data dir dhoondo."},
        "export": {"kind": "exec", "write": False, "argv": ["timew", "export"],
                   "desc": "Intervals JSON me nikaalo (read-only)."},
        "start": {"kind": "exec", "write": True, "argv": ["timew", "start"],
                  "desc": "Tracking shuru karo (approval)."},
        "stop": {"kind": "exec", "write": True, "argv": ["timew", "stop"],
                 "desc": "Tracking band karo (approval)."},
    },
    "_handlers": {"probe": _probe, "export": _export, "start": _start, "stop": _stop},
}


def info():
    return {"number": 13, "name": "Timewarrior", "repo": REPO, "license": LICENSE,
            "clone_path": CLONE_PATH, "kind": "local", "auth": "none",
            "base_url": SERVICE["base_url"], "docs": SERVICE["docs"],
            "data_paths": DATA_CANDIDATES, "binary": "timew",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False,
            "how": "CLI `timew export` (JSON) + approval-gated start/stop"}


def plan():
    return local_plan(SERVICE)


def request_plan(action, **kwargs):
    from brain.repo_local_engine import dry_run
    return dry_run(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    from brain.repo_local_engine import call_approved
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = local_tools("timewarrior", SERVICE, info=info)
