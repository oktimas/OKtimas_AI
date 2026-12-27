# -*- coding: utf-8 -*-
"""Monica REST client — Batch 14, repo #049 (monicahq/monica).

Upstream: https://github.com/monicahq/monica  · License: **AGPL-3.0**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: bearer (API token sent as `Authorization: Bearer <token>`).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://www.monicahq.com/api
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/monicahq/monica"
LICENSE = "AGPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/monicahq__monica"

SERVICE = {'name': 'monica',
 'upstream': 'https://github.com/monicahq/monica',
 'license': 'AGPL-3.0',
 'docs': 'https://www.monicahq.com/api',
 'auth': 'bearer',
 'base_url': 'https://monica.example.com/api',
 'endpoints': {'contacts': {'method': 'GET', 'path': '/contacts'},
               'contact': {'method': 'GET', 'path': '/contacts/{id}'},
               'activities': {'method': 'GET', 'path': '/activities'},
               'reminders': {'method': 'GET', 'path': '/reminders'},
               'create_contact': {'method': 'POST', 'path': '/contacts', 'write': True}}}


def info():
    return {"number": 49, "name": "Monica", "repo": REPO,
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


TOOLS = service_tools("monica", SERVICE, info=info)
