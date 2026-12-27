# -*- coding: utf-8 -*-
"""Stretchly — Batch 14, repo #9 (hovancik/stretchly).

Upstream: https://github.com/hovancik/stretchly · License: **BSD-2-Clause**
(probed 2026-12-10: raw LICENSE = "Copyright (c) 2016-, Jan Hovancik … Redistribution
and use in source and binary forms" — BSD-2, "Neither the name" clause nahi hai,
is liye ye asli BSD-2 hai, matcher bug nahi).

Integration style: **local** (Electron break-reminder). Asli surface:
electron-store ki `config.json` (microbreak/break intervals, durations) — us se
OKTIMAS break schedule **plan** kar sakta hai aur intervals badal sakta hai
(write sirf approval ke baad).

Network zero. Upstream code copy nahi.
"""
import json
import os

from brain.repo_local_engine import (check_path, first_existing, local_plan,
                                     local_tools, probe, read_json)

REPO = "https://github.com/hovancik/stretchly"
LICENSE = "BSD-2-Clause"
CLONE_PATH = "D:/OKTIMAS_REPOS/hovancik__stretchly"

CONFIG_CANDIDATES = [
    os.path.join(os.environ.get("APPDATA", ""), "Stretchly", "config.json"),
    os.path.join(os.environ.get("APPDATA", ""), "stretchly", "config.json"),
    os.path.expanduser("~/.config/Stretchly/config.json"),
    os.path.expanduser("~/.config/stretchly/config.json"),
]

KEYS = ("microbreakInterval", "breakInterval", "microbreakDuration",
        "breakDuration", "breakNotificationsIn", "microbreakNotificationsIn",
        "postpone", "postponeLimit2", "postponeLimit4", "sound", "ideas",
        "naturalBreaks", "nonNaturalBreaks", "appExclusions", "longestBreak")


def _find_config(spec=None):
    return first_existing(CONFIG_CANDIDATES, spec)


def _read_config(spec=None, path="", **kw):
    target = path or (_find_config(spec).get("path") or "")
    if not target:
        return {"ok": False, "reason": "not_found",
                "looked_at": probe(CONFIG_CANDIDATES, spec)}
    got = read_json(target, spec)
    if not got.get("ok"):
        return got
    cfg = got["data"] if isinstance(got["data"], dict) else {}
    view = {k: cfg.get(k) for k in KEYS if k in cfg}
    return {"ok": True, "path": got["path"], "settings": view,
            "all_keys": sorted(cfg)[:40],
            "microbreak_minutes": cfg.get("microbreakInterval"),
            "break_minutes": cfg.get("breakInterval")}


def _plan_breaks(spec=None, path="", count=5, start="", **kw):
    got = _read_config(spec, path=path)
    if not got.get("ok"):
        return got
    cfg = got.get("settings") or {}
    micro = cfg.get("microbreakInterval") or 10
    full = cfg.get("breakInterval") or 30
    try:
        count = max(1, min(int(count), 50))
    except (TypeError, ValueError):
        count = 5
    try:
        micro = int(micro)
        full = int(full)
    except (TypeError, ValueError):
        return {"ok": False, "error": "intervals are not integers in config"}
    rows, micro_now, full_now = [], 0, 0
    for _i in range(count):
        micro_now += micro
        row = {"after_minutes": micro_now, "type": "microbreak",
               "duration_minutes": cfg.get("microbreakDuration")}
        if full and micro_now >= full:
            row = {"after_minutes": micro_now, "type": "break",
                   "duration_minutes": cfg.get("breakDuration")}
            full += (cfg.get("breakInterval") or 30)
        rows.append(row)
    return {"ok": True, "source": got["path"], "start": start or "now",
            "microbreak_interval": micro, "break_interval": cfg.get("breakInterval"),
            "breaks": rows}


def _set_interval(spec=None, path="", microbreak_minutes=None,
                  break_minutes=None, **kw):
    target = path or (_find_config(spec).get("path") or "")
    if not target:
        return {"ok": False, "reason": "not_found",
                "looked_at": probe(CONFIG_CANDIDATES, spec)}
    chk = check_path(target, spec)
    if not chk["ok"]:
        return {"ok": False, "error": chk["reason"]}
    got = read_json(target, spec)
    if not got.get("ok"):
        return got
    cfg = got["data"] if isinstance(got["data"], dict) else {}
    if microbreak_minutes is not None:
        cfg["microbreakInterval"] = int(microbreak_minutes)
    if break_minutes is not None:
        cfg["breakInterval"] = int(break_minutes)
    try:
        with open(chk["path"], "w", encoding="utf-8") as fh:
            json.dump(cfg, fh, ensure_ascii=False, indent=2)
    except OSError as exc:
        return {"ok": False, "error": "%s" % exc, "path": chk["path"]}
    return {"ok": True, "path": chk["path"],
            "microbreakInterval": cfg.get("microbreakInterval"),
            "breakInterval": cfg.get("breakInterval"),
            "note": "Stretchly ko restart karna hoga taake naya interval lag jaye."}


SERVICE = {
    "name": "stretchly",
    "kind": "local",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://github.com/hovancik/stretchly#readme",
    "auth": "none",
    "base_url": "file://" + os.path.expanduser("~"),
    "data_paths": CONFIG_CANDIDATES,
    "operations": {
        "probe": {"kind": "probe", "write": False,
                  "desc": "Stretchly config.json dhoondo."},
        "read_config": {"kind": "read_json", "write": False,
                        "desc": "Break intervals/durations padho."},
        "plan_breaks": {"kind": "compute", "write": False,
                        "desc": "Config se next N breaks ka schedule banao."},
        "set_interval": {"kind": "write_file", "write": True,
                         "desc": "microbreak/break interval badlo (approval)."},
    },
    "_handlers": {"probe": lambda spec=None, **kw: {"ok": bool(_find_config(spec).get("exists")),
                                                  "candidates": probe(CONFIG_CANDIDATES, spec)},
                  "read_config": _read_config,
                  "plan_breaks": _plan_breaks,
                  "set_interval": _set_interval},
}


def info():
    return {"number": 9, "name": "Stretchly", "repo": REPO, "license": LICENSE,
            "clone_path": CLONE_PATH, "kind": "local", "auth": "none",
            "base_url": SERVICE["base_url"], "docs": SERVICE["docs"],
            "data_paths": CONFIG_CANDIDATES, "approval_required": True,
            "no_implicit_network": True, "upstream_code_copied": False,
            "how": "electron-store config.json read + schedule compute + gated write"}


def plan():
    return local_plan(SERVICE)


def request_plan(action, **kwargs):
    from brain.repo_local_engine import dry_run
    return dry_run(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    from brain.repo_local_engine import call_approved
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = local_tools("stretchly", SERVICE, info=info)
