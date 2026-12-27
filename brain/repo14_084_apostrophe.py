# -*- coding: utf-8 -*-
"""apostrophe — Batch 14, repo #84 (apostrophecms/apostrophe).

Upstream: https://github.com/apostrophecms/apostrophe  ·  License: **MIT**


Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `packages/apostrophecms-openapi/apostrophecms-openapi.yaml` (inside the clone) —
199 endpoints me se 24 liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **header** (header: apikey)
Base URL: spec ke `servers` se -> `http://localhost:3000/api/v1`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/apostrophecms/apostrophe"
LICENSE = "MIT"
DOCS = REPO + "#readme"
CLONE_PATH = r"D:\OKTIMAS_REPOS\apostrophecms__apostrophe"
SPEC_EVIDENCE = "packages/apostrophecms-openapi/apostrophecms-openapi.yaml"

SERVICE = {
    "name": "apostrophe",
    "upstream": REPO,
    "license": LICENSE,
    "docs": DOCS,
    "auth": "header",
    "auth_header": "apikey",
    "base_url": "http://localhost:3000/api/v1",
    "endpoints": {
        "get_apostrophecms_login_whoami": {"method": "GET", "path": "/@apostrophecms/login/whoami"},
        "get_apostrophecms_login_context": {"method": "GET", "path": "/@apostrophecms/login/context"},
        "get_apostrophecms_page": {"method": "GET", "path": "/@apostrophecms/page"},
        "get_apostrophecms_page__id": {"method": "GET", "path": "/@apostrophecms/page/{_id}"},
        "get_apostrophecms_page__id_locale_tolocale": {"method": "GET", "path": "/@apostrophecms/page/{_id}/locale/{toLocale}"},
        "get_apostrophecms_page__id_locales": {"method": "GET", "path": "/@apostrophecms/page/{_id}/locales"},
        "get_apostrophecms_user": {"method": "GET", "path": "/@apostrophecms/user"},
        "get_apostrophecms_user__id": {"method": "GET", "path": "/@apostrophecms/user/{_id}"},
        "get_apostrophecms_user__id_locale_tolocale": {"method": "GET", "path": "/@apostrophecms/user/{_id}/locale/{toLocale}"},
        "get_apostrophecms_user__id_locales": {"method": "GET", "path": "/@apostrophecms/user/{_id}/locales"},
        "get_apostrophecms_global": {"method": "GET", "path": "/@apostrophecms/global"},
        "get_apostrophecms_global__id": {"method": "GET", "path": "/@apostrophecms/global/{_id}"},
        "get_apostrophecms_global__id_locale_tolocale": {"method": "GET", "path": "/@apostrophecms/global/{_id}/locale/{toLocale}"},
        "get_apostrophecms_global__id_locales": {"method": "GET", "path": "/@apostrophecms/global/{_id}/locales"},
        "get_apostrophecms_styles": {"method": "GET", "path": "/@apostrophecms/styles"},
        "get_apostrophecms_styles_stylesheet": {"method": "GET", "path": "/@apostrophecms/styles/stylesheet"},
        "get_apostrophecms_styles__id": {"method": "GET", "path": "/@apostrophecms/styles/{_id}"},
        "get_apostrophecms_styles__id_locales": {"method": "GET", "path": "/@apostrophecms/styles/{_id}/locales"},
        "post_apostrophecms_login_login": {"method": "POST", "path": "/@apostrophecms/login/login", "write": True},
        "post_apostrophecms_login_logout": {"method": "POST", "path": "/@apostrophecms/login/logout", "write": True},
        "post_apostrophecms_login_reset_request": {"method": "POST", "path": "/@apostrophecms/login/reset-request", "write": True},
        "post_apostrophecms_login_reset": {"method": "POST", "path": "/@apostrophecms/login/reset", "write": True},
        "post_apostrophecms_login_whoami": {"method": "POST", "path": "/@apostrophecms/login/whoami", "write": True},
        "post_apostrophecms_login_context": {"method": "POST", "path": "/@apostrophecms/login/context", "write": True},
    },
}


def info():
    return {"number": 84, "name": "apostrophe", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "rest",
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": DOCS, "spec_evidence": SPEC_EVIDENCE,
            "endpoints_from_spec": 24,
            "generated_from": "repo's own OpenAPI spec (2026-12-10)",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("apostrophe", SERVICE, info=info)
