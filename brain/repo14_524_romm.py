# -*- coding: utf-8 -*-
"""RomM REST client — Batch 14, repo #524 (rommapp/romm).

Upstream: https://github.com/rommapp/romm  · License: **AGPL-3.0**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: basic (username + password / app password).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://docs.romm.app/latest/API/
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/rommapp/romm"
LICENSE = "AGPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/rommapp__romm"

SERVICE = {'name': 'romm',
 'upstream': 'https://github.com/rommapp/romm',
 'license': 'AGPL-3.0',
 'docs': 'https://docs.romm.app/latest/API/',
 'auth': 'basic',
 'base_url': 'https://romm.example.com/api',
 'endpoints': {'platforms': {'method': 'GET', 'path': '/platforms'},
               'roms': {'method': 'GET', 'path': '/roms'},
               'rom': {'method': 'GET', 'path': '/roms/{id}'},
               'search': {'method': 'GET', 'path': '/search/roms'}}}


def info():
    return {"number": 524, "name": "RomM", "repo": REPO,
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


TOOLS = service_tools("romm", SERVICE, info=info)
