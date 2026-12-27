# -*- coding: utf-8 -*-
"""Kimai REST client — Batch 14, repo #1 (kimai/kimai).

Upstream: https://github.com/kimai/kimai  · License: **AGPL-3.0-or-later**
(verified 2026-12-07 from the upstream LICENSE file by
`scripts/batch14_license_check.py`) · No upstream code copied or linked:
clean-room client over the public Kimai HTTP API (clean-room required by AGPL).

Auth: profile -> API token, sent as `Authorization: Bearer <token>`.
Self-hosted: base_url tumhara Kimai install (e.g. http://localhost:8001/api).
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/kimai/kimai"
LICENSE = "AGPL-3.0-or-later"
CLONE_PATH = "D:/OKTIMAS_REPOS/kimai__kimai"

SERVICE = {
    "name": "kimai",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://www.kimai.org/documentation/rest-api.html",
    "auth": "bearer",
    "base_url": "http://localhost:8001/api",
    "endpoints": {
        "version": {"method": "GET", "path": "/version"},
        "timesheets": {"method": "GET", "path": "/timesheets",
                       "query_defaults": {"user": "current", "size": 50}},
        "timesheet": {"method": "GET", "path": "/timesheets/{id}"},
        "start_timesheet": {"method": "POST", "path": "/timesheets", "write": True},
        "stop_timesheet": {"method": "PATCH", "path": "/timesheets/{id}/stop",
                           "write": True},
        "projects": {"method": "GET", "path": "/projects"},
        "activities": {"method": "GET", "path": "/activities"},
        "customers": {"method": "GET", "path": "/customers"},
    },
}


def info():
    return {"number": 1, "name": "Kimai", "repo": REPO, "license": LICENSE,
            "clone_path": CLONE_PATH, "auth": SERVICE["auth"],
            "base_url": SERVICE["base_url"], "docs": SERVICE["docs"],
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("kimai", SERVICE, info=info)
