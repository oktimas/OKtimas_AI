# -*- coding: utf-8 -*-
"""cloud-scanner — Batch 14, repo #289 (Boavizta/cloud-scanner).

Upstream: https://github.com/Boavizta/cloud-scanner  ·  License: **AGPL-3.0**


Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `docs/src/reference/openapi.json` (inside the clone) —
4 endpoints me se 4 liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **none**
Base URL: spec ke `servers` se -> `http://localhost:8080`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/Boavizta/cloud-scanner"
LICENSE = "AGPL-3.0"
DOCS = REPO + "#readme"
CLONE_PATH = r"D:\OKTIMAS_REPOS\boavizta__cloud-scanner"
SPEC_EVIDENCE = "docs/src/reference/openapi.json"

SERVICE = {
    "name": "cloud_scanner",
    "upstream": REPO,
    "license": LICENSE,
    "docs": DOCS,
    "auth": "none",
    "base_url": "http://localhost:8080",
    "endpoints": {
        "get_metrics": {"method": "GET", "path": "/metrics"},
        "get_inventory": {"method": "GET", "path": "/inventory"},
        "get_impacts": {"method": "GET", "path": "/impacts"},
        "post_impacts_from_arbitrary_inventory": {"method": "POST", "path": "/impacts-from-arbitrary-inventory", "write": True},
    },
}


def info():
    return {"number": 289, "name": "cloud-scanner", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "rest",
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": DOCS, "spec_evidence": SPEC_EVIDENCE,
            "endpoints_from_spec": 4,
            "generated_from": "repo's own OpenAPI spec (2026-12-10)",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("cloud_scanner", SERVICE, info=info)
