# -*- coding: utf-8 -*-
"""OpenSign — Batch 14, repo #63 (OpenSignLabs/OpenSign).

Upstream: https://github.com/OpenSignLabs/OpenSign  ·  License: **AGPL-3.0**


Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `apps/OpenSignServer/public/openapi.json` (inside the clone) —
13 endpoints me se 11 liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **header** (header: X-Parse-ApiKey)
Base URL: spec ke `servers` se -> `https://app.opensignlabs.com/api/v1`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/OpenSignLabs/OpenSign"
LICENSE = "AGPL-3.0"
DOCS = REPO + "#readme"
CLONE_PATH = r"D:\OKTIMAS_REPOS\OpenSignLabs__OpenSign"
SPEC_EVIDENCE = "apps/OpenSignServer/public/openapi.json"

SERVICE = {
    "name": "opensign",
    "upstream": REPO,
    "license": LICENSE,
    "docs": DOCS,
    "auth": "header",
    "auth_header": "X-Parse-ApiKey",
    "base_url": "https://app.opensignlabs.com/api/v1",
    "endpoints": {
        "get_documentlist": {"method": "GET", "path": "/documentlist"},
        "get_document": {"method": "GET", "path": "/document/"},
        "get_contact_contact_id": {"method": "GET", "path": "/contact/{contact_id}"},
        "get_createdocument": {"method": "GET", "path": "/createdocument"},
        "get_template_template_id": {"method": "GET", "path": "/template/{template_id}"},
        "put_getuser": {"method": "PUT", "path": "/getuser", "write": True},
        "post_getuser": {"method": "POST", "path": "/getuser", "write": True},
        "post_contact_contact_id": {"method": "POST", "path": "/contact/{contact_id}", "write": True},
        "delete_contact_contact_id": {"method": "DELETE", "path": "/contact/{contact_id}", "write": True},
        "post_contactlist": {"method": "POST", "path": "/contactlist", "write": True},
        "post_createtemplate": {"method": "POST", "path": "/createtemplate", "write": True},
    },
}


def info():
    return {"number": 63, "name": "OpenSign", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "rest",
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": DOCS, "spec_evidence": SPEC_EVIDENCE,
            "endpoints_from_spec": 11,
            "generated_from": "repo's own OpenAPI spec (2026-12-10)",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("opensign", SERVICE, info=info)
