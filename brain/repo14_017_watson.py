# -*- coding: utf-8 -*-
"""Watson — Batch 14, repo #17 (TailorDev/Watson).

Upstream: https://github.com/TailorDev/Watson · License: **MIT**
(probed 2026-12-10: raw LICENSE = "The MIT License (MIT) Copyright (c) 2015
Tailordev").

Integration style: **local + CLI**. Watson ke do asli surfaces hain:
  * `~/.config/watson/frames` — JSON: {"project": [[start_ts, stop_ts], ...]}
  * `watson` CLI (start/stop/report/status)

Ye adapter:
  * `probe`  — config dir + binary dhoondo (read-only)
  * `frames` — frames JSON parse -> per-project total time (seconds/minutes)
  * `report` — `watson report` CLI (approval-gated, human output parsed nahi,
               seedha text + exit code)
  * `start` / `stop` — Time tracking verbs (approval-gated)

Network zero, koi code copy nahi.
"""
import json
import os

from brain.repo_local_engine import (first_existing, local_plan, local_tools,
                                     probe, read_json, run_cli, which)

REPO = "https://github.com/TailorDev/Watson"
LICENSE = "MIT"
CLONE_PATH = "D:/OKTIMAS_REPOS/TailorDev__Watson"

CONFIG_CANDIDATES = [
    os.path.expanduser("~/.config/watson"),
    os.path.join(os.environ.get("APPDATA", ""), "watson"),
    os.path.expanduser("~/.watson"),
]
FRAMES_CANDIDATES = [os.path.join(d, "frames") for d in CONFIG_CANDIDATES if d]


def _probe(spec=None, **kw):
    cfg = first_existing(CONFIG_CANDIDATES, spec)
    frames = first_existing(FRAMES_CANDIDATES, spec)
    return {"ok": True, "binary": which("watson"), "config_dir": cfg,
            "frames_file": frames,
            "candidates": probe(CONFIG_CANDIDATES + FRAMES_CANDIDATES, spec)}


def _frames(spec=None, path="", **kw):
    target = path or (first_existing(FRAMES_CANDIDATES, spec).get("path") or "")
    if not target:
        return {"ok": False, "reason": "not_found",
                "looked_at": probe(FRAMES_CANDIDATES, spec)}
    got = read_json(target, spec)
    if not got.get("ok"):
        return got
    data = got["data"] if isinstance(got["data"], dict) else {}
    per_project, total_seconds, frame_count = {}, 0.0, 0
    for project, frames in data.items():
        seconds = 0.0
        if isinstance(frames, list):
            for frame in frames:
                if not isinstance(frame, (list, tuple)) or len(frame) != 2:
                    continue
                try:
                    start, stop = float(frame[0]), float(frame[1])
                except (TypeError, ValueError):
                    continue
                if stop < start:
                    continue
                seconds += stop - start
                frame_count += 1
        per_project[project] = {"seconds": round(seconds, 1),
                                "minutes": round(seconds / 60.0, 1),
                                "frames": len(frames) if isinstance(frames, list) else 0}
        total_seconds += seconds
    return {"ok": True, "path": got["path"], "frames": frame_count,
            "projects": dict(sorted(per_project.items(),
                                    key=lambda kv: -kv[1]["seconds"])),
            "total_hours": round(total_seconds / 3600.0, 2)}


def _report(spec=None, **kw):
    out = run_cli(["watson", "report"], approved=True)
    if not out.get("ok"):
        return {"ok": False, "error": out.get("error") or "watson report failed",
                "argv": out.get("argv"), "stderr": (out.get("stderr") or "")[:400]}
    return {"ok": True, "argv": out.get("argv"),
            "text": (out.get("stdout") or "").strip()[:4000]}


def _start(spec=None, project="", tags="", **kw):
    if not project:
        return {"ok": False, "error": "project required"}
    argv = ["watson", "start"] + ([tags] if tags else []) + [project]
    out = run_cli(argv, approved=True)
    return {"ok": bool(out.get("ok")), "argv": out.get("argv"),
            "stdout": (out.get("stdout") or "").strip()[:300],
            "error": out.get("error"), "stderr": (out.get("stderr") or "")[:300]}


def _stop(spec=None, **kw):
    out = run_cli(["watson", "stop"], approved=True)
    return {"ok": bool(out.get("ok")), "argv": out.get("argv"),
            "stdout": (out.get("stdout") or "").strip()[:300],
            "error": out.get("error"), "stderr": (out.get("stderr") or "")[:300]}


SERVICE = {
    "name": "watson",
    "kind": "local",
    "upstream": REPO,
    "license": LICENSE,
    "docs": REPO + "#readme",
    "auth": "none",
    "base_url": "file://" + os.path.expanduser("~/.config/watson"),
    "data_paths": CONFIG_CANDIDATES + FRAMES_CANDIDATES,
    "operations": {
        "probe": {"kind": "probe", "write": False,
                  "desc": "watson binary + config/frames dhoondo."},
        "frames": {"kind": "read_json", "write": False,
                   "desc": "frames file parse -> per-project time."},
        "report": {"kind": "exec", "write": False, "argv": ["watson", "report"],
                   "desc": "watson report (read-only)."},
        "start": {"kind": "exec", "write": True, "argv": ["watson", "start"],
                  "desc": "Tracking shuru (approval)."},
        "stop": {"kind": "exec", "write": True, "argv": ["watson", "stop"],
                 "desc": "Tracking band (approval)."},
    },
    "_handlers": {"probe": _probe, "frames": _frames, "report": _report,
                  "start": _start, "stop": _stop},
}


def info():
    return {"number": 17, "name": "Watson", "repo": REPO, "license": LICENSE,
            "clone_path": CLONE_PATH, "kind": "local", "auth": "none",
            "base_url": SERVICE["base_url"], "docs": REPO + "#readme",
            "data_paths": CONFIG_CANDIDATES + FRAMES_CANDIDATES,
            "binary": "watson", "approval_required": True,
            "no_implicit_network": True, "upstream_code_copied": False,
            "how": "frames JSON parse + approval-gated CLI (report/start/stop)"}


def plan():
    return local_plan(SERVICE)


def request_plan(action, **kwargs):
    from brain.repo_local_engine import dry_run
    return dry_run(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    from brain.repo_local_engine import call_approved
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = local_tools("watson", SERVICE, info=info)
