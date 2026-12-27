# -*- coding: utf-8 -*-
"""TheHive REST client — Batch 14, repo #470 (TheHive-Project/TheHive).

Upstream: https://github.com/TheHive-Project/TheHive  · License: **AGPL-3.0**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: bearer (API token sent as `Authorization: Bearer <token>`).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://docs.strangebee.com/thehive/api-docs/
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/TheHive-Project/TheHive"
LICENSE = "AGPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/TheHive-Project__TheHive"

SERVICE = {'name': 'thehive',
 'upstream': 'https://github.com/TheHive-Project/TheHive',
 'license': 'AGPL-3.0',
 'docs': 'https://docs.strangebee.com/thehive/api-docs/',
 'auth': 'bearer',
 'base_url': 'http://localhost:9000/api/v1',
 'endpoints': {'query': {'method': 'POST', 'path': '/query'},
               'case': {'method': 'GET', 'path': '/case/{id}'},
               'create_case': {'method': 'POST', 'path': '/case', 'write': True},
               'alert': {'method': 'GET', 'path': '/alert/{id}'}}}


def info():
    return {"number": 470, "name": "TheHive", "repo": REPO,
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


TOOLS = service_tools("thehive", SERVICE, info=info)
