# -*- coding: utf-8 -*-
"""Snipe-IT REST client — Batch 14, repo #044 (grokability/snipe-it).

Upstream: https://github.com/grokability/snipe-it  · License: **AGPL-3.0**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: bearer (API token sent as `Authorization: Bearer <token>`).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://snipe-it.readme.io/reference/api-overview
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/grokability/snipe-it"
LICENSE = "AGPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/grokability__snipe-it"

SERVICE = {'name': 'snipeit',
 'upstream': 'https://github.com/grokability/snipe-it',
 'license': 'AGPL-3.0',
 'docs': 'https://snipe-it.readme.io/reference/api-overview',
 'auth': 'bearer',
 'base_url': 'http://localhost/api/v1',
 'endpoints': {'hardware': {'method': 'GET', 'path': '/hardware'},
               'asset': {'method': 'GET', 'path': '/hardware/{id}'},
               'users': {'method': 'GET', 'path': '/users'},
               'locations': {'method': 'GET', 'path': '/locations'},
               'licenses': {'method': 'GET', 'path': '/licenses'},
               'create_asset': {'method': 'POST', 'path': '/hardware', 'write': True},
               'checkout': {'method': 'POST',
                            'path': '/hardware/{id}/checkout',
                            'write': True}}}


def info():
    return {"number": 44, "name": "Snipe-IT", "repo": REPO,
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


TOOLS = service_tools("snipeit", SERVICE, info=info)
