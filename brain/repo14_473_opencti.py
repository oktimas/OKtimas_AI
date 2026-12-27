# -*- coding: utf-8 -*-
"""OpenCTI REST client — Batch 14, repo #473 (OpenCTI-Platform/opencti).

Upstream: https://github.com/OpenCTI-Platform/opencti  · License: **Apache-2.0**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: bearer (API token sent as `Authorization: Bearer <token>`).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://docs.opencti.io/latest/reference/api/
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/OpenCTI-Platform/opencti"
LICENSE = "Apache-2.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/OpenCTI-Platform__opencti"

SERVICE = {'name': 'opencti',
 'upstream': 'https://github.com/OpenCTI-Platform/opencti',
 'license': 'Apache-2.0',
 'docs': 'https://docs.opencti.io/latest/reference/api/',
 'auth': 'bearer',
 'base_url': 'https://opencti.example.com',
 'endpoints': {'graphql': {'method': 'POST', 'path': '/graphql'}}}


def info():
    return {"number": 473, "name": "OpenCTI", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH,
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": SERVICE["docs"], "actions": sorted(SERVICE["endpoints"]),
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("opencti", SERVICE, info=info)
