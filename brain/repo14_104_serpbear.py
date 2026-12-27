# -*- coding: utf-8 -*-
"""SerpBear REST client — Batch 14, repo #104 (towfiqi/serpbear).

Upstream: https://github.com/towfiqi/serpbear  · License: **MIT**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: bearer (API token sent as `Authorization: Bearer <token>`).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://github.com/towfiqi/serpbear
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/towfiqi/serpbear"
LICENSE = "MIT"
CLONE_PATH = "D:/OKTIMAS_REPOS/towfiqi__serpbear"

SERVICE = {'name': 'serpbear',
 'upstream': 'https://github.com/towfiqi/serpbear',
 'license': 'MIT',
 'docs': 'https://github.com/towfiqi/serpbear',
 'auth': 'bearer',
 'base_url': 'https://serpbear.example.com/api',
 'endpoints': {'keywords': {'method': 'GET', 'path': '/keywords'},
               'domains': {'method': 'GET', 'path': '/domains'},
               'settings': {'method': 'GET', 'path': '/settings'},
               'add_keyword': {'method': 'POST', 'path': '/keywords', 'write': True}}}


def info():
    return {"number": 104, "name": "SerpBear", "repo": REPO,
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


TOOLS = service_tools("serpbear", SERVICE, info=info)
