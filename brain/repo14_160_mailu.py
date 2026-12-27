# -*- coding: utf-8 -*-
"""Mailu REST client — Batch 14, repo #160 (Mailu/Mailu).

Upstream: https://github.com/Mailu/Mailu  · License: **MIT**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: basic (username + password / app password).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://mailu.io/master/api.html
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/Mailu/Mailu"
LICENSE = "MIT"
CLONE_PATH = "D:/OKTIMAS_REPOS/Mailu__Mailu"

SERVICE = {'name': 'mailu',
 'upstream': 'https://github.com/Mailu/Mailu',
 'license': 'MIT',
 'docs': 'https://mailu.io/master/api.html',
 'auth': 'basic',
 'base_url': 'https://mail.example.com/api/v1',
 'endpoints': {'domains': {'method': 'GET', 'path': '/domain'},
               'users': {'method': 'GET', 'path': '/user'},
               'aliases': {'method': 'GET', 'path': '/alias'},
               'create_user': {'method': 'POST', 'path': '/user', 'write': True}}}


def info():
    return {"number": 160, "name": "Mailu", "repo": REPO,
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


TOOLS = service_tools("mailu", SERVICE, info=info)
