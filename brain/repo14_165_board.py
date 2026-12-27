# -*- coding: utf-8 -*-
"""board — Batch 14, repo #165 (RestyaPlatform/board).

Upstream: https://github.com/RestyaPlatform/board  ·  License: **no_license_file**


Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `api_explorer/swagger.json` (inside the clone) —
157 endpoints me se 24 liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **none**
Base URL: spec ke `servers` se -> `http://localhost:8080`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/RestyaPlatform/board"
LICENSE = "no_license_file"
DOCS = REPO + "#readme"
CLONE_PATH = r"D:\OKTIMAS_REPOS\RestyaPlatform__board"
SPEC_EVIDENCE = "api_explorer/swagger.json"

SERVICE = {
    "name": "board",
    "upstream": REPO,
    "license": LICENSE,
    "docs": DOCS,
    "auth": "none",
    "base_url": "http://localhost:8080",
    "endpoints": {
        "get_v1_oauth_json": {"method": "GET", "path": "/v1/oauth.json"},
        "get_v1_users_me_json": {"method": "GET", "path": "/v1/users/me.json"},
        "get_v1_users_json": {"method": "GET", "path": "/v1/users.json"},
        "get_v1_users_logout_json": {"method": "GET", "path": "/v1/users/logout.json"},
        "get_v1_users_userid_activities_json": {"method": "GET", "path": "/v1/users/{userId}/activities.json"},
        "get_v1_users_search_json": {"method": "GET", "path": "/v1/users/search.json"},
        "get_v1_users_userid_json": {"method": "GET", "path": "/v1/users/{userId}.json"},
        "get_v1_users_userid_boards_json": {"method": "GET", "path": "/v1/users/{userId}/boards.json"},
        "get_v1_users_userid_cards_json": {"method": "GET", "path": "/v1/users/{userId}/cards.json"},
        "get_v1_boards_search_json": {"method": "GET", "path": "/v1/boards/search.json"},
        "get_v1_boards_list_json": {"method": "GET", "path": "/v1/boards/list.json"},
        "get_v1_boards_json": {"method": "GET", "path": "/v1/boards.json"},
        "get_v1_settings_settingid_json": {"method": "GET", "path": "/v1/settings/{settingId}.json"},
        "get_v1_email_templates_emailtemplateid_json": {"method": "GET", "path": "/v1/email_templates/{emailTemplateId}.json"},
        "get_v1_boards_boardid_json": {"method": "GET", "path": "/v1/boards/{boardId}.json"},
        "get_v1_organizations_json": {"method": "GET", "path": "/v1/organizations.json"},
        "get_v1_organizations_organizationid_json": {"method": "GET", "path": "/v1/organizations/{organizationId}.json"},
        "get_v1_boards_boardid_lists_listid_cards_cardid_": {"method": "GET", "path": "/v1/boards/{boardId}/lists/{listId}/cards/{cardId}/activities.json"},
        "post_v1_users_json": {"method": "POST", "path": "/v1/users.json", "write": True},
        "put_v1_users_userid_json": {"method": "PUT", "path": "/v1/users/{userId}.json", "write": True},
        "delete_v1_users_userid_json": {"method": "DELETE", "path": "/v1/users/{userId}.json", "write": True},
        "post_v1_boards_json": {"method": "POST", "path": "/v1/boards.json", "write": True},
        "put_v1_email_templates_emailtemplateid_json": {"method": "PUT", "path": "/v1/email_templates/{emailTemplateId}.json", "write": True},
        "put_v1_boards_boardid_json": {"method": "PUT", "path": "/v1/boards/{boardId}.json", "write": True},
    },
}


def info():
    return {"number": 165, "name": "board", "repo": REPO,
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


TOOLS = service_tools("board", SERVICE, info=info)
