# -*- coding: utf-8 -*-
"""Workrave — Batch 14, repo #10 (rcaelers/workrave).

Upstream: https://github.com/rcaelers/workrave · License: **GPL-3.0**
(probed 2026-12-10: raw LICENSE title = "GNU GENERAL PUBLIC LICENSE Version 3").
GPL hai, is liye koi upstream code copy **nahi** — sirf user ke apne config file
ka parse (data aap ka hai, code hamara).

Integration style: **local, read-only**. Workrave apni settings INI me rakhta hai
(`workrave.ini`); us se break/pause timers padh kar OKTIMAS plan bana sakta hai.

Network zero.
"""
import os

from brain.repo_local_engine import (first_existing, local_plan, local_tools,
                                     probe, read_text)

REPO = "https://github.com/rcaelers/workrave"
LICENSE = "GPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/rcaelers__workrave"

INI_CANDIDATES = [
    os.path.join(os.environ.get("APPDATA", ""), "workrave", "workrave.ini"),
    os.path.expanduser("~/.config/workrave/workrave.ini"),
    os.path.expanduser("~/.workrave/workrave.ini"),
]


def _parse_ini(text):
    sections, cur = {}, ""
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line or line.startswith((";", "#")):
            continue
        if line.startswith("[") and line.endswith("]"):
            cur = line[1:-1].strip()
            sections.setdefault(cur, {})
            continue
        if "=" in line:
            key, _, val = line.partition("=")
            sections.setdefault(cur, {})[key.strip()] = val.strip()
    return sections


def _find(spec=None):
    return first_existing(INI_CANDIDATES, spec)


def _read_ini(spec=None, path="", **kw):
    target = path or (_find(spec).get("path") or "")
    if not target:
        return {"ok": False, "reason": "not_found",
                "looked_at": probe(INI_CANDIDATES, spec)}
    got = read_text(target, spec)
    if not got.get("ok"):
        return got
    sections = _parse_ini(got["text"])
    timers = {}
    for name, kv in sections.items():
        for key, val in kv.items():
            low = key.lower()
            if "limit" in low or "enabled" in low or "autoreset" in low.replace("_", ""):
                timers["%s/%s" % (name, key)] = val
    return {"ok": True, "path": got["path"], "sections": sorted(sections),
            "timers": timers, "timer_count": len(timers)}


def _plan(spec=None, path="", **kw):
    got = _read_ini(spec, path=path)
    if not got.get("ok"):
        return got
    rows = []
    for key, val in (got.get("timers") or {}).items():
        if not key.lower().endswith("/limit"):
            continue
        try:
            seconds = int(val)
        except (TypeError, ValueError):
            continue
        rows.append({"timer": key.split("/")[0], "limit_seconds": seconds,
                     "limit_minutes": round(seconds / 60.0, 1)})
    rows.sort(key=lambda r: r["limit_seconds"])
    return {"ok": True, "source": got["path"], "timers": rows,
            "note": "Workrave apna schedule khud chalata hai; ye sirf us ki "
                    "limits padhta hai."}


SERVICE = {
    "name": "workrave",
    "kind": "local",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://workrave.org/documentation/",
    "auth": "none",
    "base_url": "file://" + os.path.expanduser("~"),
    "data_paths": INI_CANDIDATES,
    "operations": {
        "probe": {"kind": "probe", "write": False,
                  "desc": "workrave.ini dhoondo."},
        "read_config": {"kind": "read_text", "write": False,
                        "desc": "INI sections + timer keys padho."},
        "plan": {"kind": "compute", "write": False,
                 "desc": "Timer limits ko minutes me nikaalo."},
    },
    "_handlers": {
        "probe": lambda spec=None, **kw: {"ok": bool(_find(spec).get("exists")),
                                          "candidates": probe(INI_CANDIDATES, spec)},
        "read_config": _read_ini,
        "plan": _plan,
    },
}


def info():
    return {"number": 10, "name": "Workrave", "repo": REPO, "license": LICENSE,
            "clone_path": CLONE_PATH, "kind": "local", "auth": "none",
            "base_url": SERVICE["base_url"], "docs": SERVICE["docs"],
            "data_paths": INI_CANDIDATES, "approval_required": True,
            "no_implicit_network": True, "upstream_code_copied": False,
            "gpl_note": "GPL-3.0 upstream: koi code copy nahi, sirf user ka config parse",
            "how": "workrave.ini parse (read-only)"}


def plan():
    return local_plan(SERVICE)


def request_plan(action, **kwargs):
    from brain.repo_local_engine import dry_run
    return dry_run(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    from brain.repo_local_engine import call_approved
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = local_tools("workrave", SERVICE, info=info)
