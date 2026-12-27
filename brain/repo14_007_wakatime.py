# -*- coding: utf-8 -*-
"""WakaTime CLI — Batch 14, repo #7 (wakatime/wakatime-cli).

Upstream: https://github.com/wakatime/wakatime-cli  · License: **BSD-3-Clause**
(verified 2026-12-10 from the GitHub API `license.spdx_id` = `BSD-3-Clause`;
the Go CLI itself is not vendored here).

Integration surface: WakaTime **REST API v1**, jise wakatime-cli hi call karta
hai (heartbeats bhejna, summaries lena). Is liye OKTIMAS ke paas wahi data
capability aa jaati hai jo CLI/plugins ke paas hai — bina binary shim ke:

  current_user     -> GET  /users/current
  summaries        -> GET  /users/current/summaries?start=&end=
  durations        -> GET  /users/current/durations?date=
  heartbeats       -> GET  /users/current/heartbeats?date=
  projects         -> GET  /users/current/projects
  goals            -> GET  /users/current/goals
  stats            -> GET  /users/current/stats/{range}
  send_heartbeats  -> POST /users/current/heartbeats.bulk   (write)

Auth: API key (WakaTime profile -> API key), query param `api_key`.
Key kabhi return/log me nahi jaata — engine mask karta hai, aur har call ke liye
`approved=True` lazmi hai.
"""
from brain import wakatime_api
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/wakatime/wakatime-cli"
LICENSE = "BSD-3-Clause"
CLONE_PATH = "D:/OKTIMAS_REPOS/wakatime__wakatime-cli"

# Spec shared hai (brain/wakatime_api.py) — waka-readme #22 bhi wahi use karta hai.
SERVICE = wakatime_api.service("wakatime", upstream=REPO, license=LICENSE,
                               docs="https://wakatime.com/developers")


def info():
    return {"number": 7, "name": "WakaTime CLI", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH,
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": SERVICE["docs"], "binary_vendored": False,
            "api_surface": "WakaTime REST API v1 (same surface the CLI uses)",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("wakatime", SERVICE, info=info)
