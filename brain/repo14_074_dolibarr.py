# -*- coding: utf-8 -*-
"""Dolibarr REST client — Batch 14, repo #074 (Dolibarr/dolibarr).

Upstream: https://github.com/Dolibarr/dolibarr  · License: **GPL-3.0**
(verified 2026-12-09 from the GitHub API licence field) · No upstream code
copied or linked: clean-room client over the public HTTP API.

Auth: api_key_param (API key as a query parameter).
Self-hosted: set base_url to your own install, or pass it per call.
Docs: https://wiki.dolibarr.org/index.php/Module_Web_Services_API_REST_(developer)
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/Dolibarr/dolibarr"
LICENSE = "GPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/Dolibarr__dolibarr"

SERVICE = {'name': 'dolibarr',
 'upstream': 'https://github.com/Dolibarr/dolibarr',
 'license': 'GPL-3.0',
 'docs': 'https://wiki.dolibarr.org/index.php/Module_Web_Services_API_REST_(developer)',
 'auth': 'api_key_param',
 'base_url': 'http://localhost/dolibarr/api/index.php',
 'endpoints': {'thirdparties': {'method': 'GET', 'path': '/thirdparties'},
               'invoices': {'method': 'GET', 'path': '/invoices'},
               'contacts': {'method': 'GET', 'path': '/contacts'},
               'products': {'method': 'GET', 'path': '/products'},
               'users': {'method': 'GET', 'path': '/users'},
               'create_thirdparty': {'method': 'POST', 'path': '/thirdparties', 'write': True}},
 'auth_param': 'DOLAPIKEY'}


def info():
    return {"number": 74, "name": "Dolibarr", "repo": REPO,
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


TOOLS = service_tools("dolibarr", SERVICE, info=info)
