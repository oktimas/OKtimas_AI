# -*- coding: utf-8 -*-
"""Wiki.js REST client — Batch 14, repo #191 (Requarks/wiki).

Upstream: https://github.com/Requarks/wiki  · License: **AGPL-3.0**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: bearer (API token sent as `Authorization: Bearer <token>`).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://docs.requarks.io/dev/api
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/Requarks/wiki"
LICENSE = "AGPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/Requarks__wiki"

SERVICE = {'name': 'wikijs',
 'upstream': 'https://github.com/Requarks/wiki',
 'license': 'AGPL-3.0',
 'docs': 'https://docs.requarks.io/dev/api',
 'auth': 'bearer',
 'base_url': 'https://wiki.example.com',
 'endpoints': {'graphql': {'method': 'POST', 'path': '/graphql'}}}


def info():
    return {"number": 191, "name": "Wiki.js", "repo": REPO,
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


TOOLS = service_tools("wikijs", SERVICE, info=info)
