# -*- coding: utf-8 -*-
"""CTFd REST client — Batch 14, repo #461 (CTFd/CTFd).

Upstream: https://github.com/CTFd/CTFd  · License: **Apache-2.0**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: header (API key in a named header).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://docs.ctfd.io/docs/api/redoc
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/CTFd/CTFd"
LICENSE = "Apache-2.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/CTFd__CTFd"

SERVICE = {'name': 'ctfd',
 'upstream': 'https://github.com/CTFd/CTFd',
 'license': 'Apache-2.0',
 'docs': 'https://docs.ctfd.io/docs/api/redoc',
 'auth': 'header',
 'base_url': 'https://ctfd.example.com',
 'endpoints': {'challenges': {'method': 'GET', 'path': '/api/v1/challenges'},
               'challenge': {'method': 'GET', 'path': '/api/v1/challenges/{id}'},
               'users': {'method': 'GET', 'path': '/api/v1/users'},
               'teams': {'method': 'GET', 'path': '/api/v1/teams'},
               'scoreboard': {'method': 'GET', 'path': '/api/v1/scoreboard'},
               'submissions': {'method': 'GET', 'path': '/api/v1/submissions'}},
 'auth_header': 'Authorization',
 'auth_prefix': 'Token '}


def info():
    return {"number": 461, "name": "CTFd", "repo": REPO,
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


TOOLS = service_tools("ctfd", SERVICE, info=info)
