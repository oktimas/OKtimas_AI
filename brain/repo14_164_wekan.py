# -*- coding: utf-8 -*-
"""Wekan REST client — Batch 14, repo #164 (wekan/wekan).

Upstream: https://github.com/wekan/wekan  · License: **MIT**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: bearer (API token sent as `Authorization: Bearer <token>`).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://github.com/wekan/wekan/wiki/REST-API
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/wekan/wekan"
LICENSE = "MIT"
CLONE_PATH = "D:/OKTIMAS_REPOS/wekan__wekan"

SERVICE = {'name': 'wekan',
 'upstream': 'https://github.com/wekan/wekan',
 'license': 'MIT',
 'docs': 'https://github.com/wekan/wekan/wiki/REST-API',
 'auth': 'bearer',
 'base_url': 'http://localhost:3000/api',
 'endpoints': {'boards': {'method': 'GET', 'path': '/boards'},
               'board': {'method': 'GET', 'path': '/boards/{boardId}'},
               'lists': {'method': 'GET', 'path': '/boards/{boardId}/lists'},
               'cards': {'method': 'GET', 'path': '/boards/{boardId}/lists/{listId}/cards'},
               'create_card': {'method': 'POST',
                               'path': '/boards/{boardId}/lists/{listId}/cards',
                               'write': True}}}


def info():
    return {"number": 164, "name": "Wekan", "repo": REPO,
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


TOOLS = service_tools("wekan", SERVICE, info=info)
