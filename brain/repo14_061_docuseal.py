# -*- coding: utf-8 -*-
"""docuseal — Batch 14, repo #61 (docusealco/docuseal).

Upstream: https://github.com/docusealco/docuseal  ·  License: **AGPL-3.0**


Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `docs/openapi.json` (inside the clone) —
23 endpoints me se 13 liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **header** (header: X-Auth-Token)
Base URL: spec ke `servers` se -> `https://api.docuseal.com`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/docusealco/docuseal"
LICENSE = "AGPL-3.0"
DOCS = REPO + "#readme"
CLONE_PATH = r"D:\OKTIMAS_REPOS\docusealco__docuseal"
SPEC_EVIDENCE = "docs/openapi.json"

SERVICE = {
    "name": "docuseal",
    "upstream": REPO,
    "license": LICENSE,
    "docs": DOCS,
    "auth": "header",
    "auth_header": "X-Auth-Token",
    "base_url": "https://api.docuseal.com",
    "endpoints": {
        "get_templates": {"method": "GET", "path": "/templates"},
        "get_templates_id": {"method": "GET", "path": "/templates/{id}"},
        "get_submissions": {"method": "GET", "path": "/submissions"},
        "get_submissions_id": {"method": "GET", "path": "/submissions/{id}"},
        "get_submissions_id_documents": {"method": "GET", "path": "/submissions/{id}/documents"},
        "get_submitters_id": {"method": "GET", "path": "/submitters/{id}"},
        "get_submitters": {"method": "GET", "path": "/submitters"},
        "delete_templates_id": {"method": "DELETE", "path": "/templates/{id}", "write": True},
        "put_templates_id": {"method": "PUT", "path": "/templates/{id}", "write": True},
        "post_submissions": {"method": "POST", "path": "/submissions", "write": True},
        "delete_submissions_id": {"method": "DELETE", "path": "/submissions/{id}", "write": True},
        "put_submissions_id": {"method": "PUT", "path": "/submissions/{id}", "write": True},
        "post_submissions_emails": {"method": "POST", "path": "/submissions/emails", "write": True},
    },
}


def info():
    return {"number": 61, "name": "docuseal", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "rest",
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": DOCS, "spec_evidence": SPEC_EVIDENCE,
            "endpoints_from_spec": 13,
            "generated_from": "repo's own OpenAPI spec (2026-12-10)",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("docuseal", SERVICE, info=info)
