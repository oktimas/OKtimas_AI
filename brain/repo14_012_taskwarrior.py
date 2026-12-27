# -*- coding: utf-8 -*-
"""Taskwarrior — Batch 14, repo #12 (GothenburgBitFactory/taskwarrior).

Upstream: https://github.com/GothenburgBitFactory/taskwarrior · License: **MIT**
(probed 2026-12-10: raw LICENSE = "The MIT License").

Integration style: **local + CLI**. Taskwarrior ki asli API = us ka CLI.
Sab se safe, structured surface: `task export` (JSON array). Ye adapter:
  * data dir + binary dhoondta hai (read-only),
  * `export` (CLI, approval-gated) -> JSON tasks -> counts/tags/due summary,
  * `add` (write, approval-gated) -> ek task add karta hai.

Network zero. Koi upstream code copy nahi.
"""
import json
import os

from brain.repo_local_engine import (first_existing, local_plan, local_tools,
                                     probe, run_cli, which)

REPO = "https://github.com/GothenburgBitFactory/taskwarrior"
LICENSE = "MIT"
CLONE_PATH = "D:/OKTIMAS_REPOS/GothenburgBitFactory__taskwarrior"

DATA_CANDIDATES = [
    os.path.expanduser("~/.task"),
    os.path.join(os.environ.get("APPDATA", ""), "task"),
    os.path.expanduser("~/.taskrc"),
]


def _probe(spec=None, **kw):
    found = first_existing(DATA_CANDIDATES, spec)
    return {"ok": True, "binary": which("task"), "data": found,
            "candidates": probe(DATA_CANDIDATES, spec)}


def _export(spec=None, filter_expr="", **kw):
    argv = ["task"] + ([filter_expr] if filter_expr else []) + ["export"]
    out = run_cli(argv, approved=True)
    if not out.get("ok"):
        return {"ok": False, "error": out.get("error") or "task export failed",
                "argv": out.get("argv"), "stderr": (out.get("stderr") or "")[:400]}
    text = (out.get("stdout") or "").strip()
    if not text:
        return {"ok": True, "tasks": 0, "argv": out.get("argv"),
                "note": "task export ne kuch nahi diya (khali list?)"}
    try:
        rows = json.loads(text)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "export JSON parse nahi hua: %s" % exc,
                "head": text[:200]}
    if not isinstance(rows, list):
        return {"ok": False, "error": "unexpected export shape"}
    pending = [t for t in rows if t.get("status") == "pending"]
    done = [t for t in rows if t.get("status") == "completed"]
    projects = sorted({t.get("project") for t in rows if t.get("project")})
    tags = sorted({tag for t in rows for tag in (t.get("tags") or [])})
    with_due = [t for t in pending if t.get("due")]
    return {"ok": True, "tasks": len(rows), "pending": len(pending),
            "completed": len(done), "projects": projects[:20], "tags": tags[:30],
            "pending_with_due": len(with_due),
            "urgency_top": sorted(
                ({"uuid": t.get("uuid"), "desc": t.get("description"),
                  "urgency": t.get("urgency")} for t in pending),
                key=lambda r: -(r.get("urgency") or 0))[:5],
            "argv": out.get("argv")}


def _add(spec=None, description="", project="", **kw):
    if not description:
        return {"ok": False, "error": "description required"}
    argv = ["task", "add"] + ([("project:" + project)] if project else []) + [description]
    out = run_cli(argv, approved=True)
    if not out.get("ok"):
        return {"ok": False, "error": out.get("error") or "task add failed",
                "argv": out.get("argv"), "stderr": (out.get("stderr") or "")[:400]}
    return {"ok": True, "argv": out.get("argv"),
            "stdout": (out.get("stdout") or "").strip()[:300]}


SERVICE = {
    "name": "taskwarrior",
    "kind": "local",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://taskwarrior.org/docs/",
    "auth": "none",
    "base_url": "file://" + os.path.expanduser("~/.task"),
    "data_paths": DATA_CANDIDATES,
    "operations": {
        "probe": {"kind": "probe", "write": False,
                  "desc": "task binary + data dir dhoondo."},
        "export": {"kind": "exec", "write": False, "argv": ["task", "export"],
                   "desc": "task export -> JSON tasks (read-only)."},
        "add": {"kind": "exec", "write": True, "argv": ["task", "add", "<desc>"],
                "desc": "Naya task add karo (approval)."},
    },
    "_handlers": {"probe": _probe, "export": _export, "add": _add},
}


def info():
    return {"number": 12, "name": "Taskwarrior", "repo": REPO, "license": LICENSE,
            "clone_path": CLONE_PATH, "kind": "local", "auth": "none",
            "base_url": SERVICE["base_url"], "docs": SERVICE["docs"],
            "data_paths": DATA_CANDIDATES, "binary": "task",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False,
            "how": "CLI `task export` (JSON) + approval-gated `task add`"}


def plan():
    return local_plan(SERVICE)


def request_plan(action, **kwargs):
    from brain.repo_local_engine import dry_run
    return dry_run(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    from brain.repo_local_engine import call_approved
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = local_tools("taskwarrior", SERVICE, info=info)
