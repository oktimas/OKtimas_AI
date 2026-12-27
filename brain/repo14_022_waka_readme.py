# -*- coding: utf-8 -*-
"""waka-readme — Batch 14, repo #22 (athul/waka-readme).

Upstream: https://github.com/athul/waka-readme · License: **MIT** (probed
2026-12-10: raw LICENSE = "MIT License Copyright (c) 2020 ATHUL CYRIAC AJAY").

Integration style: **hybrid** — repo ka kaam hi "WakaTime stats ko README card
me badalna" hai, is liye OKTIMAS me wo capability native hai:
  * REST: WakaTime API v1 (spec `brain/wakatime_api.py` me shared) — `stats`,
    `summaries`, `current_user`, ...
  * Offline: `waka_readme_stats(payload)` + `waka_readme_markdown(payload)` —
    payload se top languages + Markdown table (koi network nahi). Ye wo hissa
    hai jo waka-readme README me daalta hai, magar hamara clean-room code.

Koi upstream code copy nahi (MIT hone ke bawajood clean-room rakha gaya).
"""
from brain import waka_stats, wakatime_api
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/athul/waka-readme"
LICENSE = "MIT"
CLONE_PATH = "D:/OKTIMAS_REPOS/athul__waka-readme"

SERVICE = wakatime_api.service("waka_readme", upstream=REPO, license=LICENSE,
                               docs="https://wakatime.com/developers")


def info():
    return {"number": 22, "name": "waka-readme", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "rest+offline",
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": SERVICE["docs"], "extra_tools": ["waka_readme_stats",
                                                     "waka_readme_markdown"],
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False,
            "how": "WakaTime API + offline stats->Markdown renderer"}


def plan():
    out = service_plan(SERVICE)
    out["offline_tools"] = ["waka_readme_stats", "waka_readme_markdown"]
    return out


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


def _stats(payload=None, limit=12, **kw):
    return waka_stats.summarize(payload if payload is not None else {},
                                limit=limit)


def _markdown(payload=None, title="WakaTime stats", limit=12, **kw):
    summary = waka_stats.summarize(payload if payload is not None else {},
                                   limit=limit)
    return {"ok": summary["ok"], "summary": summary,
            "markdown": waka_stats.render_markdown(summary, title=title)}


TOOLS = service_tools("waka_readme", SERVICE, info=info)
TOOLS["waka_readme_stats"] = {
    "func": _stats,
    "desc": "WakaTime stats/summaries payload -> top languages + shares (offline).",
    "params": ["payload", "limit"]}
TOOLS["waka_readme_markdown"] = {
    "func": _markdown,
    "desc": "Payload -> README-ready Markdown table with bars (offline).",
    "params": ["payload", "title", "limit"]}
