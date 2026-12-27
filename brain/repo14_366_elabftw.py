# -*- coding: utf-8 -*-
"""eLabFTW REST client — Batch 14, repo #366 (elabftw/elabftw).

Upstream: https://github.com/elabftw/elabftw  · License: **AGPL-3.0**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: header (API key in a named header).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://doc.elabftw.net/api/v2/
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/elabftw/elabftw"
LICENSE = "AGPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/elabftw__elabftw"

SERVICE = {'name': 'elabftw',
 'upstream': 'https://github.com/elabftw/elabftw',
 'license': 'AGPL-3.0',
 'docs': 'https://doc.elabftw.net/api/v2/',
 'auth': 'header',
 'base_url': 'https://elab.example.com/api/v2',
 'endpoints': {'experiments': {'method': 'GET', 'path': '/experiments'},
               'experiment': {'method': 'GET', 'path': '/experiments/{id}'},
               'items': {'method': 'GET', 'path': '/items'},
               'users': {'method': 'GET', 'path': '/users'},
               'create_experiment': {'method': 'POST', 'path': '/experiments', 'write': True}}}


def info():
    return {"number": 366, "name": "eLabFTW", "repo": REPO,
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


TOOLS = service_tools("elabftw", SERVICE, info=info)
