# -*- coding: utf-8 -*-
"""Sleek — Batch 14, repo #16 (ransome1/sleek).

Upstream: https://github.com/ransome1/sleek · License: **MIT**
(probed 2026-12-10: raw LICENSE = "MIT License Copyright (c) 2021 to present
Robin Ahle").

Integration style: **local**. Sleek ek todo.txt GUI hai — data surface wahi
plain-text todo.txt format hai jo #15 me implement kiya. Is liye parser shared
hai (`brain/todo_txt.py`), duplicate code nahi.

Sleek koi fixed data path enforce nahi karta (app ki settings me file chunti
hai), is liye ye adapter:
  * `probe` — Sleek ke config dirs + standard todo.txt locations dekhta hai
  * `read`  — us file ka summary (overdue/due-soon/projects)
  * `add`   — naya task append (approval-gated)

Network zero, koi code copy nahi.
"""
import os

from brain import todo_txt
from brain.repo_local_engine import (local_plan, local_tools, probe)

REPO = "https://github.com/ransome1/sleek"
LICENSE = "MIT"
CLONE_PATH = "D:/OKTIMAS_REPOS/ransome1__sleek"

SLEEK_DIRS = [
    os.path.expanduser("~/.config/sleek"),
    os.path.join(os.environ.get("APPDATA", ""), "sleek"),
]
CANDIDATES = todo_txt.candidate_paths([
    os.path.join(d, "todos.txt") for d in SLEEK_DIRS if d
] + [os.path.join(d, "todo.txt") for d in SLEEK_DIRS if d])


def _probe(spec=None, **kw):
    found = todo_txt.find_file(CANDIDATES)
    return {"ok": bool(found.get("exists")), "found": found,
            "sleek_dirs": probe(SLEEK_DIRS, spec),
            "candidates": probe(CANDIDATES, spec),
            "note": "Sleek apni settings me koi bhi todo.txt file khol sakta hai; "
                    "yahan wahi paths check hote hain jo commonly use hote hain."}


def _read(spec=None, path="", today="", **kw):
    got = todo_txt.read_file(path, CANDIDATES, today=today)
    if not got.get("ok"):
        return got
    return got


def _add(spec=None, path="", text="", priority="", project="", context="",
         due="", **kw):
    return todo_txt.add_item(path, CANDIDATES, text, priority=priority,
                             project=project, context=context, due=due)


SERVICE = {
    "name": "sleek",
    "kind": "local",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://github.com/ransome1/sleek#readme",
    "auth": "none",
    "base_url": "file://" + os.path.expanduser("~"),
    "data_paths": CANDIDATES,
    "operations": {
        "probe": {"kind": "probe", "write": False,
                  "desc": "Sleek config dirs + todo.txt locations dhoondo."},
        "read": {"kind": "read_text", "write": False,
                 "desc": "todo.txt parse + summary (overdue/due-soon)."},
        "add": {"kind": "append", "write": True,
                "desc": "Naya task append karo (approval)."},
    },
    "_handlers": {"probe": _probe, "read": _read, "add": _add},
}


def info():
    return {"number": 16, "name": "Sleek", "repo": REPO, "license": LICENSE,
            "clone_path": CLONE_PATH, "kind": "local", "auth": "none",
            "base_url": SERVICE["base_url"], "docs": SERVICE["docs"],
            "data_paths": CANDIDATES, "approval_required": True,
            "no_implicit_network": True, "upstream_code_copied": False,
            "shared_code": "brain/todo_txt.py (same parser as todo.txt-cli #15)",
            "how": "todo.txt parse + approval-gated append"}


def plan():
    return local_plan(SERVICE)


def request_plan(action, **kwargs):
    from brain.repo_local_engine import dry_run
    return dry_run(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    from brain.repo_local_engine import call_approved
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = local_tools("sleek", SERVICE, info=info)
