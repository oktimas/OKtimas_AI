# -*- coding: utf-8 -*-
"""Planka — Batch 14, repo #171 (plankanban/planka).

Upstream: https://github.com/plankanban/planka
Licence: **PLANKA Community License v1.1 ("Fair Use License")** — OSI licence
**nahi**. Ye adapter clean-room hai: koi code copy nahi, sirf aap ke apne
self-hosted Planka instance ke REST API se baat. Licence ki Permitted Use
(personal / internal / hobby / non-profit) ke andar ye chalna theek hai;
**commercial hosting** as a service prohibited hai (restricted use). OKTIMAS
personal agent hai, is liye compatible. Terms: LICENSE.md (clone me).

Endpoints **guessing se nahi** — `D:\\OKTIMAS_REPOS\\plankanban__planka` ke
`server/config/routes.js` se extract kiye gaye (`scripts/repo14_api_extract.py`,
2026-12-10). Verb + path dono wahi hain; sirf `:id` ko `{id}` likha gaya hai
taake engine substitution kar sake.

Auth: per-user API key -> header `X-Api-Key` (server/api/hooks/current-user
me evidence). Port: docker-compose `3000:1337` -> host par `http://localhost:3000`.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/plankanban/planka"
LICENSE = "LicenseRef-PLANKA-Community-1.1 (Fair Use, non-OSI)"
CLONE_PATH = "D:/OKTIMAS_REPOS/plankanban__planka"
EVIDENCE = "server/config/routes.js (extracted 2026-12-10)"

SERVICE = {
    "name": "planka",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://docs.planka.cloud/",
    "auth": "header",
    "auth_header": "X-Api-Key",
    "base_url": "http://localhost:3000/api",
    "endpoints": {
        # reads (routes.js:168-208)
        "bootstrap": {"method": "GET", "path": "/bootstrap"},
        "terms": {"method": "GET", "path": "/terms"},
        "config": {"method": "GET", "path": "/config"},
        "users": {"method": "GET", "path": "/users"},
        "user": {"method": "GET", "path": "/users/{id}"},
        "projects": {"method": "GET", "path": "/projects"},
        "project": {"method": "GET", "path": "/projects/{id}"},
        "webhooks": {"method": "GET", "path": "/webhooks"},
        # writes
        "create_project": {"method": "POST", "path": "/projects", "write": True},
        "update_project": {"method": "PATCH", "path": "/projects/{id}",
                           "write": True},
        "delete_project": {"method": "DELETE", "path": "/projects/{id}",
                           "write": True},
        "create_user": {"method": "POST", "path": "/users", "write": True},
        "create_webhook": {"method": "POST", "path": "/webhooks", "write": True},
        "delete_webhook": {"method": "DELETE", "path": "/webhooks/{id}",
                           "write": True},
    },
}


def info():
    return {"number": 171, "name": "Planka", "repo": REPO, "license": LICENSE,
            "clone_path": CLONE_PATH, "kind": "rest", "auth": SERVICE["auth"],
            "auth_header": SERVICE["auth_header"],
            "base_url": SERVICE["base_url"], "docs": SERVICE["docs"],
            "endpoint_evidence": EVIDENCE,
            "licence_verdict": "non-OSI (Fair Use): personal/internal use theek; "
                               "commercial hosting-as-a-service prohibited",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("planka", SERVICE, info=info)
