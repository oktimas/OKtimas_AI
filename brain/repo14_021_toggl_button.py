# -*- coding: utf-8 -*-
"""Toggl Button — Batch 14, repo #21 (toggl/toggl-button).

Upstream: https://github.com/toggl/toggl-button · License: **Apache-2.0**
(probed 2026-12-10: raw LICENSE = "Apache License Version 2.0, January 2004").

Integration style: **REST (Toggl Track API v9)** — browser extension ka backend
bhi wahi API hai. Spec `brain/toggl_api.py` me shared hai (Toggl Desktop #20 bhi
wahi use karta hai), is liye yahan koi duplicate endpoint list nahi.

Auth: token = username, password = "api_token". Har call `approved=True` par.
Koi upstream code copy nahi (Apache-2.0 attribution sirf docstring me).
"""
from brain import toggl_api
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/toggl/toggl-button"
LICENSE = "Apache-2.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/toggl__toggl-button"

SERVICE = toggl_api.service(
    "toggl_button", upstream=REPO, license=LICENSE,
    docs="https://developers.track.toggl.com/docs/")


def info():
    return {"number": 21, "name": "Toggl Button", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "rest",
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": SERVICE["docs"], "api": "Toggl Track API v9",
            "shared_spec": "brain/toggl_api.py (same as Toggl Desktop #20)",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("toggl_button", SERVICE, info=info)
