# -*- coding: utf-8 -*-
"""ActivityWatch Server — Batch 14, repo #6 (ActivityWatch/aw-server).

Upstream: https://github.com/ActivityWatch/aw-server  · License: **MPL-2.0**
(verified 2026-12-10 from `LICENSE.txt` and from the GitHub API
`license.spdx_id` = `MPL-2.0`; the earlier card said GPL-3.0 — corrected).

Clean-room client: upstream code copy nahi hui. Surface = aw-server ka public
REST API (`/api/0`), jo aw-core ke buckets + events + query ops expose karta hai:

  buckets          -> GET    /buckets/
  bucket           -> GET    /buckets/{bucket_id}
  bucket_events    -> GET    /buckets/{bucket_id}/events
  event_count      -> GET    /buckets/{bucket_id}/eventcount
  heartbeat        -> POST   /buckets/{bucket_id}/heartbeat   (write)
  insert_events    -> POST   /buckets/{bucket_id}/events      (write)
  create_bucket    -> POST   /buckets/{bucket_id}             (write)
  delete_bucket    -> DELETE /buckets/{bucket_id}             (write)
  export_bucket    -> GET    /buckets/{bucket_id}/export
  query            -> POST   /query/                          (write)

Read/write split engine khud flag karta hai, is liye koi dangerous verb chhupa
nahi rehta. Har call `approved=True` ke bagair refuse hoti hai.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/ActivityWatch/aw-server"
LICENSE = "MPL-2.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/activitywatch__aw-server"

SERVICE = {
    "name": "aw_server",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://docs.activitywatch.net/en/latest/api/rest.html",
    "auth": "none",
    "base_url": "http://localhost:5600/api/0",
    "endpoints": {
        "info": {"method": "GET", "path": "/info"},
        "buckets": {"method": "GET", "path": "/buckets/"},
        "bucket": {"method": "GET", "path": "/buckets/{bucket_id}"},
        "bucket_events": {"method": "GET", "path": "/buckets/{bucket_id}/events",
                          "query_defaults": {"limit": 100}},
        "event_count": {"method": "GET", "path": "/buckets/{bucket_id}/eventcount"},
        "export_bucket": {"method": "GET", "path": "/buckets/{bucket_id}/export"},
        "heartbeat": {"method": "POST", "path": "/buckets/{bucket_id}/heartbeat",
                      "write": True},
        "insert_events": {"method": "POST", "path": "/buckets/{bucket_id}/events",
                          "write": True},
        "create_bucket": {"method": "POST", "path": "/buckets/{bucket_id}",
                          "write": True},
        "delete_bucket": {"method": "DELETE", "path": "/buckets/{bucket_id}",
                          "write": True},
        "query": {"method": "POST", "path": "/query/", "write": True},
    },
}


def info():
    return {"number": 6, "name": "ActivityWatch Server", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH,
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": SERVICE["docs"], "approval_required": True,
            "no_implicit_network": True, "upstream_code_copied": False,
            "license_correction": "card said GPL-3.0; upstream is MPL-2.0"}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("aw_server", SERVICE, info=info)
