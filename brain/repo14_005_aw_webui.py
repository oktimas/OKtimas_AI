# -*- coding: utf-8 -*-
"""ActivityWatch Web UI — Batch 14, repo #5 (ActivityWatch/aw-webui).

Upstream: https://github.com/ActivityWatch/aw-webui  · License: **MPL-2.0**
(verified 2026-12-10 from the upstream `LICENSE.txt` = "Mozilla Public License
Version 2.0", and from the GitHub API `license.spdx_id` = `MPL-2.0`).
The earlier repo card said GPL-3.0 — that was wrong and is corrected.

No upstream code copied or vendored: this is a clean-room client over the
ActivityWatch **server** HTTP API (`aw-server`, default `http://localhost:5600`),
jo wahi data surface hai jo aw-webui browser me dikhata hai (timeline, buckets,
events, query). Is liye OKTIMAS khud ActivityWatch ka "UI layer" ban sakta hai:
data server se, presentation OKTIMAS ke andar.

Auth: none — aw-server local-first hai (localhost bind). Agar aap ne aw-server
ko network par khola hai to apne reverse proxy ki auth lagayein; is client me
koi credential hardcode nahi hota.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/ActivityWatch/aw-webui"
LICENSE = "MPL-2.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/activitywatch__aw-webui"
SERVER_REPO = "https://github.com/ActivityWatch/aw-server"

SERVICE = {
    "name": "aw_webui",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://docs.activitywatch.net/en/latest/api/rest.html",
    "auth": "none",
    "base_url": "http://localhost:5600/api/0",
    "endpoints": {
        # server facts (same info the web UI shows in its status page)
        "info": {"method": "GET", "path": "/info"},
        "buckets": {"method": "GET", "path": "/buckets/"},
        # timeline / activity views in aw-webui are events reads
        "bucket_events": {"method": "GET", "path": "/buckets/{bucket_id}/events",
                          "query_defaults": {"limit": 100}},
        "event_count": {"method": "GET", "path": "/buckets/{bucket_id}/eventcount"},
        # the web UI's charts/aggregations go through the query endpoint
        "query": {"method": "POST", "path": "/query/", "write": True},
    },
}


def info():
    return {"number": 5, "name": "ActivityWatch Web UI", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH,
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": SERVICE["docs"], "data_source": SERVER_REPO,
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False,
            "license_correction": "card said GPL-3.0; upstream is MPL-2.0"}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("aw_webui", SERVICE, info=info)
