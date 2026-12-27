# -*- coding: utf-8 -*-
"""Super Productivity — Batch 14, repo #8 (johannesjo/super-productivity).

Upstream: https://github.com/johannesjo/super-productivity · License: **MIT**
(probed 2026-12-10 via raw LICENSE: "MIT License Copyright (c) 2018 Johannes
Millan").

Integration style: **local** (Electron app, koi server API nahi). Uska asli data
surface `Settings → Sync & Backup → Export data` ka JSON hai (IndexedDB ka
snapshot). Ye adapter us export ko padhta hai aur real numbers deta hai:
tasks, done, projects, time spent. Network zero, koi code copy nahi.

Kuch na mile to saaf kehta hai — `{ok: False, reason: "not_found"}`.
"""
import os

from brain.repo_local_engine import (first_existing, local_plan, local_tools,
                                     probe, read_json)

REPO = "https://github.com/johannesjo/super-productivity"
LICENSE = "MIT"
CLONE_PATH = "D:/OKTIMAS_REPOS/johannesjo__super-productivity"

CONFIG_DIRS = [
    os.path.join(os.environ.get("APPDATA", ""), "super-productivity"),
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "super-productivity"),
    os.path.expanduser("~/.config/super-productivity"),
]


def _sum_time_spent(task):
    total = 0
    spent = task.get("timeSpentOnDay") or {}
    if isinstance(spent, dict):
        for _day, ms in spent.items():
            try:
                total += int(ms or 0)
            except (TypeError, ValueError):
                continue
    return total


def _read_export(spec=None, path="", **kw):
    if not path:
        return {"ok": False, "error": "path required: Super Productivity ka JSON "
                                      "export (Settings -> Sync & Backup -> Export)"}
    got = read_json(path, spec)
    if not got.get("ok"):
        return got
    data = got["data"]
    payload = data.get("data") if isinstance(data, dict) and "data" in data else data
    if not isinstance(payload, dict):
        return {"ok": False, "error": "unexpected export shape (no data object)",
                "path": got["path"]}
    task_block = payload.get("task") or {}
    entities = task_block.get("entities") if isinstance(task_block, dict) else {}
    entities = entities if isinstance(entities, dict) else {}
    tasks = list(entities.values())
    done = sum(1 for t in tasks if isinstance(t, dict) and t.get("isDone"))
    time_ms = sum(_sum_time_spent(t) for t in tasks if isinstance(t, dict))
    projects = payload.get("project") or {}
    proj_count = len((projects.get("entities") or {}) if isinstance(projects, dict) else {})
    tags = payload.get("tag") or {}
    tag_count = len((tags.get("entities") or {}) if isinstance(tags, dict) else {})
    return {"ok": True, "path": got["path"], "export_version": data.get("version")
            if isinstance(data, dict) else None,
            "tasks": len(tasks), "done": done, "open": len(tasks) - done,
            "projects": proj_count, "tags": tag_count,
            "time_spent_minutes": round(time_ms / 60000.0, 1),
            "top_keys": sorted(payload)[:12]}


def _probe(spec=None, **kw):
    found = first_existing(CONFIG_DIRS, spec)
    return {"ok": bool(found.get("exists")), "candidates": probe(CONFIG_DIRS, spec),
            "note": "Super Productivity ka data IndexedDB me hai; app se JSON "
                    "export karke `read_export` ko path do."}


SERVICE = {
    "name": "super_productivity",
    "kind": "local",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://github.com/johannesjo/super-productivity#readme",
    "auth": "none",
    "base_url": "file://" + os.path.expanduser("~"),
    "data_paths": CONFIG_DIRS,
    "operations": {
        "probe": {"kind": "probe", "write": False,
                  "desc": "Config/data directory dhoondo (read-only)."},
        "read_export": {"kind": "read_json", "write": False,
                        "desc": "App ke JSON export se tasks/time nikaalo."},
    },
    "_handlers": {"probe": _probe, "read_export": _read_export},
}


def info():
    return {"number": 8, "name": "Super Productivity", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "local",
            "auth": "none", "base_url": SERVICE["base_url"],
            "docs": SERVICE["docs"], "data_paths": CONFIG_DIRS,
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False,
            "how": "JSON export parse (IndexedDB snapshot), read-only"}


def plan():
    return local_plan(SERVICE)


def request_plan(action, **kwargs):
    from brain.repo_local_engine import dry_run
    return dry_run(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    from brain.repo_local_engine import call_approved
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = local_tools("super_productivity", SERVICE, info=info)
