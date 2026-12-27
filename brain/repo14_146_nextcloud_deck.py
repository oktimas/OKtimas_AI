# -*- coding: utf-8 -*-
"""Nextcloud Deck REST client — Batch 14, repo #146 (nextcloud/deck).

Upstream: https://github.com/nextcloud/deck  · License: **AGPL-3.0**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: basic (username + password / app password).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://deck.readthedocs.io/en/latest/API/
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/nextcloud/deck"
LICENSE = "AGPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/nextcloud__deck"

SERVICE = {'name': 'nextcloud_deck',
 'upstream': 'https://github.com/nextcloud/deck',
 'license': 'AGPL-3.0',
 'docs': 'https://deck.readthedocs.io/en/latest/API/',
 'auth': 'basic',
 'base_url': 'https://cloud.example.com/ocs/v2.php/apps/deck/api/v1.0',
 'endpoints': {'boards': {'method': 'GET', 'path': '/boards'},
               'board': {'method': 'GET', 'path': '/boards/{boardId}'},
               'stacks': {'method': 'GET', 'path': '/boards/{boardId}/stacks'},
               'cards': {'method': 'GET', 'path': '/boards/{boardId}/stacks/{stackId}/cards'},
               'create_card': {'method': 'POST',
                               'path': '/boards/{boardId}/stacks/{stackId}/cards',
                               'write': True}},
 'static_headers': {'OCS-APIRequest': 'true'}}


def info():
    return {"number": 146, "name": "Nextcloud Deck", "repo": REPO,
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


TOOLS = service_tools("nextcloud_deck", SERVICE, info=info)
