# -*- coding: utf-8 -*-
"""Toggl Desktop — Batch 14, repo #20 (toggl-open-source/toggldesktop).

Upstream: https://github.com/toggl-open-source/toggldesktop · License:
**BSD-3-Clause** (probed 2026-12-10: raw LICENSE = "Copyright (c) 2019, TOGGL
LLC … Redistribution and use in source and binary forms … Neither the name" —
is liye BSD-3, BSD-2 nahi; purana audit BSD-2 kehta tha, corrected.)

Integration style: **REST (Toggl Track API v9)**. Desktop app ka asli backend
wahi API hai; is liye OKTIMAS us API se seedha time entries, projects, tags
padh sakta hai aur (approval ke baad) entry create/stop kar sakta hai.

Auth: token = username, password = "api_token" (engine ka `auth: basic`).
Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain import toggl_api
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/toggl-open-source/toggldesktop"
LICENSE = "BSD-3-Clause"
CLONE_PATH = "D:/OKTIMAS_REPOS/toggl-open-source__toggldesktop"

SERVICE = toggl_api.service(
    "toggldesktop", upstream=REPO, license=LICENSE,
    docs="https://developers.track.toggl.com/docs/")


def info():
    return {"number": 20, "name": "Toggl Desktop", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "rest",
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": SERVICE["docs"], "api": "Toggl Track API v9",
            "auth_note": "username=API token, password='api_token'",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False,
            "license_correction": "earlier audit said BSD-2-Clause; LICENSE text "
                                  "has the 'Neither the name' clause -> BSD-3-Clause"}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("toggldesktop", SERVICE, info=info)
