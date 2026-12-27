# -*- coding: utf-8 -*-
"""Panoptes — Batch 14, repo #251 (zooniverse/Panoptes).

Upstream: https://github.com/zooniverse/Panoptes · License: **Apache-2.0**
(audit: `brain/data/batch14_license_check.jsonl`).

Integration style: **GraphQL/REST hybrid**, endpoints clone ke `config/routes.rb`
se (2026-12-16):
    POST /graphql  (GraphQL endpoint — asli data API)
    GET  /me · GET /recents · POST /classifications_export (JSON)
Baqi routes HTML pages hain (sign_in etc.) — unhe adapter me shamil nahi kiya
(wo APIs nahi hain, jhoot hoga).
"""
import json

from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/zooniverse/Panoptes"
LICENSE = "Apache-2.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/zooniverse__Panoptes"
EVIDENCE = "config/routes.rb (26 routes, GraphQL + JSON endpoints, 2026-12-16)"

SERVICE = {
    "name": "panoptes",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://api.zooniverse.org/",
    "auth": "bearer",
    "base_url": "https://panoptes-staging.zooniverse.org",
    "endpoints": {
        "me": {"method": "GET", "path": "/me"},
        "recents": {"method": "GET", "path": "/recents"},
        "graphql": {"method": "POST", "path": "/graphql", "write": True},
        "classifications_export": {"method": "POST",
                                   "path": "/classifications_export",
                                   "write": True},
    },
}


def info():
    return {"number": 251, "name": "Panoptes", "repo": REPO, "license": LICENSE,
            "clone_path": CLONE_PATH, "kind": "rest", "auth": SERVICE["auth"],
            "base_url": SERVICE["base_url"], "docs": SERVICE["docs"],
            "endpoint_evidence": EVIDENCE, "api": "GraphQL at /graphql",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


def _graphql_plan(query="", variables=None, **kw):
    """Offline helper: GraphQL request body banao (network nahi)."""
    if not query:
        return {"ok": False, "error": "query required",
                "hint": 'e.g. "{ me { id login } }"'}
    body = {"query": query}
    if variables:
        body["variables"] = variables
    return {"ok": True, "endpoint": SERVICE["base_url"] + "/graphql",
            "method": "POST", "body": json.dumps(body)[:4000],
            "note": "call 'graphql' action se, approved=True ke sath bhejein"}


TOOLS = service_tools("panoptes", SERVICE, info=info)
TOOLS["panoptes_graphql_plan"] = {
    "func": _graphql_plan,
    "desc": "GraphQL body banao (offline) — Panoptes /graphql ke liye.",
    "params": ["query", "variables"]}
