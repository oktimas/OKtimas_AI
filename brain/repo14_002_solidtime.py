# -*- coding: utf-8 -*-
"""Solidtime REST client — Batch 14, repo #2 (solidtime-io/solidtime).

Upstream: https://github.com/solidtime-io/solidtime · License: **AGPL-3.0**
(verified 2026-12-07 from the upstream LICENSE file by
`scripts/batch14_license_check.py`) · No upstream code copied or linked:
clean-room client over the repo's own OpenAPI document
(`openapi.json`, fetched 2026-12-07, saved at brain/data/solidtime_openapi.json).

Contract as published by upstream:
  servers: https://app.solidtime.io/api   (self-host: <your-host>/api)
  security: oauth2  -> `Authorization: Bearer <token>`
  paths (4 resources, 2026-12-07):
    GET/POST      /v1/organization/{organization}/projects
    GET/PUT/DELETE /v1/organization/{organization}/projects/{project}
    GET/POST      /v1/organization/{organization}/time-entries
    GET/PUT/DELETE /v1/organization/{organization}/time-entries/{timeEntry}
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/solidtime-io/solidtime"
LICENSE = "AGPL-3.0"
CLONE_PATH = "D:/OKTIMAS_REPOS/solidtime-io__solidtime"

SERVICE = {
    "name": "solidtime",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://github.com/solidtime-io/solidtime/blob/main/openapi.json",
    "auth": "bearer",
    "base_url": "http://localhost/api",
    "endpoints": {
        "projects": {"method": "GET",
                     "path": "/v1/organization/{organization}/projects"},
        "create_project": {"method": "POST",
                           "path": "/v1/organization/{organization}/projects",
                           "write": True},
        "project": {"method": "GET",
                    "path": "/v1/organization/{organization}/projects/{project}"},
        "update_project": {"method": "PUT",
                           "path": "/v1/organization/{organization}/projects/{project}",
                           "write": True},
        "delete_project": {"method": "DELETE",
                           "path": "/v1/organization/{organization}/projects/{project}",
                           "write": True},
        "time_entries": {"method": "GET",
                         "path": "/v1/organization/{organization}/time-entries"},
        "create_time_entry": {"method": "POST",
                              "path": "/v1/organization/{organization}/time-entries",
                              "write": True},
        "time_entry": {"method": "GET",
                       "path": "/v1/organization/{organization}/time-entries/{timeEntry}"},
        "update_time_entry": {"method": "PUT",
                              "path": "/v1/organization/{organization}/time-entries/{timeEntry}",
                              "write": True},
        "delete_time_entry": {"method": "DELETE",
                              "path": "/v1/organization/{organization}/time-entries/{timeEntry}",
                              "write": True},
    },
}


def info():
    return {"number": 2, "name": "Solidtime", "repo": REPO, "license": LICENSE,
            "clone_path": CLONE_PATH, "auth": SERVICE["auth"],
            "base_url": SERVICE["base_url"], "docs": SERVICE["docs"],
            "contract_source": "upstream openapi.json (fetched 2026-12-07)",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False, "upstream_code_linked": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("solidtime", SERVICE, info=info)
