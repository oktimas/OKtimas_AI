# -*- coding: utf-8 -*-
"""signserver-ce — Batch 14, repo #64 (Keyfactor/signserver-ce).

Upstream: https://github.com/Keyfactor/signserver-ce  ·  License: **LGPL-2.1**


Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `signserver/doc/openapi.json` (inside the clone) —
9 endpoints me se 8 liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **none**
Base URL: spec ke `servers` se -> `http://localhost:8080`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/Keyfactor/signserver-ce"
LICENSE = "LGPL-2.1"
DOCS = REPO + "#readme"
CLONE_PATH = r"D:\OKTIMAS_REPOS\Keyfactor__signserver-ce"
SPEC_EVIDENCE = "signserver/doc/openapi.json"

SERVICE = {
    "name": "signserver_ce",
    "upstream": REPO,
    "license": LICENSE,
    "docs": DOCS,
    "auth": "none",
    "base_url": "http://localhost:8080",
    "endpoints": {
        "get_signserver_rest_v1_workers": {"method": "GET", "path": "/signserver/rest/v1/workers"},
        "get_signserver_rest_v1_workers_id": {"method": "GET", "path": "/signserver/rest/v1/workers/{id}"},
        "post_signserver_rest_v1_workers": {"method": "POST", "path": "/signserver/rest/v1/workers", "write": True},
        "post_signserver_rest_v1_workers_reload": {"method": "POST", "path": "/signserver/rest/v1/workers/reload", "write": True},
        "post_signserver_rest_v1_workers_idorname_process": {"method": "POST", "path": "/signserver/rest/v1/workers/{idOrName}/process", "write": True},
        "patch_signserver_rest_v1_workers_id": {"method": "PATCH", "path": "/signserver/rest/v1/workers/{id}", "write": True},
        "put_signserver_rest_v1_workers_id": {"method": "PUT", "path": "/signserver/rest/v1/workers/{id}", "write": True},
        "delete_signserver_rest_v1_workers_id": {"method": "DELETE", "path": "/signserver/rest/v1/workers/{id}", "write": True},
    },
}


def info():
    return {"number": 64, "name": "signserver-ce", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "rest",
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": DOCS, "spec_evidence": SPEC_EVIDENCE,
            "endpoints_from_spec": 8,
            "generated_from": "repo's own OpenAPI spec (2026-12-10)",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("signserver_ce", SERVICE, info=info)
