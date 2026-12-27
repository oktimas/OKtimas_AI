# -*- coding: utf-8 -*-
"""ActivityWatch REST client — Batch 14, repo #4 (ActivityWatch/activitywatch).

Upstream: https://github.com/ActivityWatch/activitywatch · License: **MPL-2.0**
(verified 2026-12-10 — local `LICENSE.txt` first line = "Mozilla Public License
Version 2.0" aur GitHub API `license.spdx_id` = `MPL-2.0`. Pehle yahan GPL-3.0
likha tha; wo galat tha, kyunki MPL-2.0 ka text §3.3 me "GNU General Public
License, Version 3" ka zikr karta hai aur purana naive matcher usi ko pakad
leta tha. aw-webui aur aw-server bhi MPL-2.0 hain.)
No upstream code copied or linked: clean-room client over the public local
REST API (MPL clean-room preference).

Auth: none on a localhost install (aw-server binds 127.0.0.1:5600). Agar tum
remote/reverse-proxy use karo to host ke network rules par depend karta hai.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/ActivityWatch/activitywatch"
LICENSE = "MPL-2.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/ActivityWatch__activitywatch"

SERVICE = {
    "name": "activitywatch",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://docs.activitywatch.net/en/latest/api/rest.html",
    "auth": "none",
    "base_url": "http://localhost:5600/api/0",
    "endpoints": {
        "info": {"method": "GET", "path": "/info"},
        "buckets": {"method": "GET", "path": "/buckets/"},
        "bucket": {"method": "GET", "path": "/buckets/{bucket_id}"},
        "events": {"method": "GET", "path": "/buckets/{bucket_id}/events",
                   "query_defaults": {"limit": 100}},
        "add_event": {"method": "POST", "path": "/buckets/{bucket_id}/events",
                      "write": True},
        "heartbeat": {"method": "POST",
                      "path": "/buckets/{bucket_id}/heartbeat", "write": True},
        "export": {"method": "GET", "path": "/export"},
    },
}


def info():
    return {"number": 4, "name": "ActivityWatch", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH,
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": SERVICE["docs"], "approval_required": True,
            "no_implicit_network": True, "upstream_code_copied": False,
            "license_correction": "declared GPL-3.0 before 2026-12-10; "
                                  "upstream LICENSE.txt + GitHub API say MPL-2.0"}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("activitywatch", SERVICE, info=info)
