# -*- coding: utf-8 -*-
"""Vikunja — Batch 14, repo #161 (go-vikunja/vikunja).

Upstream: https://github.com/go-vikunja/vikunja · License: **AGPL-3.0-or-later**
(audit file: `brain/data/batch14_license_check.jsonl`; upstream LICENSE me
"GNU AFFERO GENERAL PUBLIC LICENSE … or later" hai).

Integration style: **REST (Vikunja API v1)**, clean-room — AGPL hai is liye koi
upstream code copy ya link nahi. Endpoints public API docs se (v1):
  `GET  /api/v1/projects` · `GET /api/v1/projects/{project}`
  `GET  /api/v1/projects/{project}/tasks` · `PUT /api/v1/tasks/{id}`
  `POST /api/v1/projects/{project}/tasks` …

Auth: API token -> `Authorization: Bearer <token>` (Vikunja Settings → API Tokens).
Base: apna instance, e.g. `http://localhost:3456/api/v1`.

NOTE: ye adapter haath se likha gaya hai (spec-generated files ke upar overwrite
nahi hona chahiye) — generator "GENERATED_FROM_SPEC" marker dekhta hai.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/go-vikunja/vikunja"
LICENSE = "AGPL-3.0-or-later"
CLONE_PATH = "D:/OKTIMAS_REPOS/go-vikunja__vikunja"

SERVICE = {
    "name": "vikunja",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://vikunja.io/docs/api/",
    "auth": "bearer",
    "base_url": "http://localhost:3456/api/v1",
    "endpoints": {
        "current_user": {"method": "GET", "path": "/user"},
        "info": {"method": "GET", "path": "/info"},
        "projects": {"method": "GET", "path": "/projects"},
        "project": {"method": "GET", "path": "/projects/{project}"},
        "project_tasks": {"method": "GET", "path": "/projects/{project}/tasks"},
        "task": {"method": "GET", "path": "/tasks/{id}"},
        "labels": {"method": "GET", "path": "/labels"},
        "teams": {"method": "GET", "path": "/teams"},
        "create_project": {"method": "PUT", "path": "/projects", "write": True},
        "create_task": {"method": "PUT", "path": "/projects/{project}/tasks",
                        "write": True},
        "update_task": {"method": "POST", "path": "/tasks/{id}", "write": True},
        "delete_task": {"method": "DELETE", "path": "/tasks/{id}", "write": True},
    },
}


def info():
    return {"number": 161, "name": "Vikunja", "repo": REPO, "license": LICENSE,
            "clone_path": CLONE_PATH, "kind": "rest", "auth": SERVICE["auth"],
            "base_url": SERVICE["base_url"], "docs": SERVICE["docs"],
            "api": "Vikunja API v1", "approval_required": True,
            "no_implicit_network": True, "upstream_code_copied": False,
            "upstream_code_linked": False,
            "agpl_note": "AGPL-3.0-or-later: clean-room client, koi code copy/link nahi"}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("vikunja", SERVICE, info=info)
