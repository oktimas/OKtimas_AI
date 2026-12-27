# -*- coding: utf-8 -*-
"""Taiga REST client — Batch 14, repo #167 (taigaio/taiga-back).

Upstream: https://github.com/taigaio/taiga-back  · License: **MPL-2.0**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: bearer (API token sent as `Authorization: Bearer <token>`).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://docs.taiga.io/api.html
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/taigaio/taiga-back"
LICENSE = "MPL-2.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/taigaio__taiga-back"

SERVICE = {'name': 'taiga',
 'upstream': 'https://github.com/taigaio/taiga-back',
 'license': 'MPL-2.0',
 'docs': 'https://docs.taiga.io/api.html',
 'auth': 'bearer',
 'base_url': 'https://taiga.example.com/api/v1',
 'endpoints': {'projects': {'method': 'GET', 'path': '/projects'},
               'project': {'method': 'GET', 'path': '/projects/{id}'},
               'userstories': {'method': 'GET', 'path': '/userstories'},
               'tasks': {'method': 'GET', 'path': '/tasks'},
               'issues': {'method': 'GET', 'path': '/issues'},
               'milestones': {'method': 'GET', 'path': '/milestones'}}}


def info():
    return {"number": 167, "name": "Taiga", "repo": REPO,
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


TOOLS = service_tools("taiga", SERVICE, info=info)
