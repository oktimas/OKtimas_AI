# -*- coding: utf-8 -*-
"""todo.txt CLI — Batch 14, repo #15 (todotxt/todo.txt-cli).

Upstream: https://github.com/todotxt/todo.txt-cli · License: **GPL-3.0**
(probed 2026-12-10: raw LICENSE title = "GNU GENERAL PUBLIC LICENSE Version 3").
GPL-3.0 => clean-room: koi shell code copy nahi. Sirf **format** implement kiya
hai (`brain/todo_txt.py`), jo public spec hai — aap ki todo.txt file aap ki hai.

Integration style: **local**. Data surface = plain text todo.txt file. Ye adapter:
  * `probe` — common locations me todo.txt dhoondta hai (read-only)
  * `read` — parse + summary (open/done/overdue/due-soon, projects, contexts)
  * `add` — naya task append (approval-gated)

Network zero.
"""
import os

from brain import todo_txt
from brain.repo_local_engine import local_plan, local_tools, probe

REPO = "https://github.com/todotxt/todo.txt-cli"
LICENSE = "GPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/todotxt__todo.txt-cli"

CANDIDATES = todo_txt.candidate_paths([
    os.path.join(os.environ["TODO_DIR"], "todo.txt")
    if os.environ.get("TODO_DIR") else "",
])


def _find(spec=None):
    return todo_txt.find_file(CANDIDATES)


def _probe(spec=None, **kw):
    found = _find(spec)
    return {"ok": bool(found.get("exists")), "found": found,
            "candidates": probe(CANDIDATES, spec),
            "env_TODO_FILE": os.environ.get("TODO_FILE", ""),
            "env_TODO_DIR": os.environ.get("TODO_DIR", "")}


def _read(spec=None, path="", today="", **kw):
    # shared parser: brain/todo_txt.py (Sleek #16 bhi wahi use karta hai)
    return todo_txt.read_file(path, CANDIDATES, today=today)


def _add(spec=None, path="", text="", priority="", project="", context="",
         due="", **kw):
    return todo_txt.add_item(path, CANDIDATES, text, priority=priority,
                             project=project, context=context, due=due)


SERVICE = {
    "name": "todo_txt",
    "kind": "local",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://github.com/todotxt/todo.txt",
    "auth": "none",
    "base_url": "file://" + os.path.expanduser("~/todo.txt"),
    "data_paths": CANDIDATES,
    "operations": {
        "probe": {"kind": "probe", "write": False,
                  "desc": "todo.txt file dhoondo (TODO_FILE/TODO_DIR respect)."},
        "read": {"kind": "read_text", "write": False,
                 "desc": "Parse + summary (overdue/due-soon/projects)."},
        "add": {"kind": "append", "write": True,
                "desc": "Naya task append karo (approval)."},
    },
    "_handlers": {"probe": _probe, "read": _read, "add": _add},
}


def info():
    return {"number": 15, "name": "todo.txt CLI", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "local",
            "auth": "none", "base_url": SERVICE["base_url"],
            "docs": SERVICE["docs"], "data_paths": CANDIDATES,
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False,
            "gpl_note": "GPL-3.0 upstream: shell code copy nahi; sirf public "
                        "todo.txt format implement kiya gaya",
            "how": "plain-text todo.txt parse + approval-gated append"}


def plan():
    return local_plan(SERVICE)


def request_plan(action, **kwargs):
    from brain.repo_local_engine import dry_run
    return dry_run(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    from brain.repo_local_engine import call_approved
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = local_tools("todo_txt", SERVICE, info=info)
