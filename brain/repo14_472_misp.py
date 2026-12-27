# -*- coding: utf-8 -*-
"""MISP REST client — Batch 14, repo #472 (MISP/MISP).

Upstream: https://github.com/MISP/MISP  · License: **AGPL-3.0**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: header (API key in a named header).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://www.misp-project.org/openapi/
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/MISP/MISP"
LICENSE = "AGPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/MISP__MISP"

SERVICE = {'name': 'misp',
 'upstream': 'https://github.com/MISP/MISP',
 'license': 'AGPL-3.0',
 'docs': 'https://www.misp-project.org/openapi/',
 'auth': 'header',
 'base_url': 'https://misp.example.com',
 'endpoints': {'search_events': {'method': 'POST', 'path': '/events/restSearch'},
               'search_attributes': {'method': 'POST', 'path': '/attributes/restSearch'},
               'events': {'method': 'GET', 'path': '/events'},
               'tags': {'method': 'GET', 'path': '/tags'},
               'create_event': {'method': 'POST', 'path': '/events/add', 'write': True}}}


def info():
    return {"number": 472, "name": "MISP", "repo": REPO,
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


TOOLS = service_tools("misp", SERVICE, info=info)
