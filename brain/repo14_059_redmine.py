# -*- coding: utf-8 -*-
"""Redmine REST client — Batch 14, repo #059 (redmine/redmine).

Upstream: https://github.com/redmine/redmine  · License: **GPL-2.0**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: header (API key in a named header).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://www.redmine.org/projects/redmine/wiki/Rest_api
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/redmine/redmine"
LICENSE = "GPL-2.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/redmine__redmine"

SERVICE = {'name': 'redmine',
 'upstream': 'https://github.com/redmine/redmine',
 'license': 'GPL-2.0',
 'docs': 'https://www.redmine.org/projects/redmine/wiki/Rest_api',
 'auth': 'header',
 'base_url': 'http://localhost:3000',
 'endpoints': {'projects': {'method': 'GET', 'path': '/projects.json'},
               'issues': {'method': 'GET', 'path': '/issues.json'},
               'issue': {'method': 'GET', 'path': '/issues/{id}.json'},
               'time_entries': {'method': 'GET', 'path': '/time_entries.json'},
               'users': {'method': 'GET', 'path': '/users.json'},
               'create_issue': {'method': 'POST', 'path': '/issues.json', 'write': True},
               'update_issue': {'method': 'PUT', 'path': '/issues/{id}.json', 'write': True}},
 'auth_header': 'X-Redmine-API-Key'}


def info():
    return {"number": 59, "name": "Redmine", "repo": REPO,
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


TOOLS = service_tools("redmine", SERVICE, info=info)
