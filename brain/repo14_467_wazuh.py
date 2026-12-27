# -*- coding: utf-8 -*-
"""Wazuh REST client — Batch 14, repo #467 (wazuh/wazuh).

Upstream: https://github.com/wazuh/wazuh  · License: **AGPL-3.0-or-later / GPL-2.0-only (mixed)**
(verified 2026-12-09 from upstream LICENSE@main: engine = AGPL-3.0-or-later,
shared libs = GPL-2.0-only OR AGPL-3.0-or-later, rest = GPL-2.0) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: basic (username + password / app password).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://documentation.wazuh.com/current/user-manual/api/reference.html
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/wazuh/wazuh"
LICENSE = "AGPL-3.0-or-later / GPL-2.0-only (mixed)"
CLONE_PATH = "D:/OKTIMAS_REPOS/wazuh__wazuh"

SERVICE = {'name': 'wazuh',
 'upstream': 'https://github.com/wazuh/wazuh',
 'license': 'AGPL-3.0-or-later / GPL-2.0-only (mixed)',
 'docs': 'https://documentation.wazuh.com/current/user-manual/api/reference.html',
 'auth': 'basic',
 'base_url': 'https://localhost:55000',
 'endpoints': {'authenticate': {'method': 'POST', 'path': '/security/user/authenticate'},
               'manager_info': {'method': 'GET', 'path': '/manager/info'},
               'agents': {'method': 'GET', 'path': '/agents'},
               'agent': {'method': 'GET', 'path': '/agents/{agent_id}'},
               'security_users': {'method': 'GET', 'path': '/security/users'}}}


def info():
    return {"number": 467, "name": "Wazuh", "repo": REPO,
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


TOOLS = service_tools("wazuh", SERVICE, info=info)
