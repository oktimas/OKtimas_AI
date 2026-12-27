# -*- coding: utf-8 -*-
"""Etherpad REST client — Batch 14, repo #204 (ether/etherpad-lite).

Upstream: https://github.com/ether/etherpad-lite  · License: **Apache-2.0**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: api_key_param (API key as a query parameter).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://etherpad.org/doc/v1.9.0/
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/ether/etherpad-lite"
LICENSE = "Apache-2.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/ether__etherpad-lite"

SERVICE = {'name': 'etherpad',
 'upstream': 'https://github.com/ether/etherpad-lite',
 'license': 'Apache-2.0',
 'docs': 'https://etherpad.org/doc/v1.9.0/',
 'auth': 'api_key_param',
 'base_url': 'http://localhost:9001/api/1.2.15',
 'endpoints': {'list_pads': {'method': 'GET', 'path': '/listAllPads'},
               'list_groups': {'method': 'GET', 'path': '/listAllGroups'},
               'create_group': {'method': 'POST', 'path': '/createGroup', 'write': True},
               'create_author': {'method': 'POST', 'path': '/createAuthor', 'write': True}},
 'auth_param': 'apikey'}


def info():
    return {"number": 204, "name": "Etherpad", "repo": REPO,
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


TOOLS = service_tools("etherpad", SERVICE, info=info)
