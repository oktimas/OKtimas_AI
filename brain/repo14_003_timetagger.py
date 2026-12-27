# -*- coding: utf-8 -*-
"""TimeTagger REST client — Batch 14, repo #003 (almarklein/timetagger).

Upstream: https://github.com/almarklein/timetagger  · License: **GPL-3.0**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: basic (username + password / app password).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://timetagger.readthedocs.io
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/almarklein/timetagger"
LICENSE = "GPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/almarklein__timetagger"

SERVICE = {'name': 'timetagger',
 'upstream': 'https://github.com/almarklein/timetagger',
 'license': 'GPL-3.0',
 'docs': 'https://timetagger.readthedocs.io',
 'auth': 'basic',
 'base_url': 'http://localhost:3111/api/v3',
 'endpoints': {'settings': {'method': 'GET', 'path': '/settings'},
               'records_today': {'method': 'GET', 'path': '/records/today'},
               'records_range': {'method': 'GET', 'path': '/records/{t1}-{t2}'},
               'add_record': {'method': 'POST', 'path': '/records', 'write': True}}}


def info():
    return {"number": 3, "name": "TimeTagger", "repo": REPO,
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


TOOLS = service_tools("timetagger", SERVICE, info=info)
