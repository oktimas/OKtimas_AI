# -*- coding: utf-8 -*-
"""focalboard — Batch 14, repo #166 (mattermost/focalboard).

Upstream: https://github.com/mattermost/focalboard  ·  License: **unrecognised**


Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `server/swagger/swagger.yml` (inside the clone) —
72 endpoints me se 24 liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **header** (header: Authorization)
Base URL: spec ke `servers` se -> `http://localhost/api/v2`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/mattermost/focalboard"
LICENSE = "unrecognised"
DOCS = REPO + "#readme"
CLONE_PATH = r"D:\OKTIMAS_REPOS\mattermost__focalboard"
SPEC_EVIDENCE = "server/swagger/swagger.yml"

SERVICE = {
    "name": "focalboard",
    "upstream": REPO,
    "license": LICENSE,
    "docs": DOCS,
    "auth": "header",
    "auth_header": "Authorization",
    "base_url": "http://localhost/api/v2",
    "endpoints": {
        "get_api_v2_teams_teamid_notifyadminupgrade": {"method": "GET", "path": "/api/v2/teams/{teamID}/notifyadminupgrade"},
        "get_boards_boardid": {"method": "GET", "path": "/boards/{boardID}"},
        "get_boards_boardid_archive_export": {"method": "GET", "path": "/boards/{boardID}/archive/export"},
        "get_boards_boardid_blocks": {"method": "GET", "path": "/boards/{boardID}/blocks"},
        "get_boards_boardid_cards": {"method": "GET", "path": "/boards/{boardID}/cards"},
        "get_boards_boardid_members": {"method": "GET", "path": "/boards/{boardID}/members"},
        "get_boards_boardid_metadata": {"method": "GET", "path": "/boards/{boardID}/metadata"},
        "get_boards_boardid_sharing": {"method": "GET", "path": "/boards/{boardID}/sharing"},
        "get_boards_search": {"method": "GET", "path": "/boards/search"},
        "get_cards_cardid": {"method": "GET", "path": "/cards/{cardID}"},
        "get_clientconfig": {"method": "GET", "path": "/clientConfig"},
        "get_files_teams_teamid_boardid_filename": {"method": "GET", "path": "/files/teams/{teamID}/{boardID}/{filename}"},
        "get_hello": {"method": "GET", "path": "/hello"},
        "get_limits": {"method": "GET", "path": "/limits"},
        "get_ping": {"method": "GET", "path": "/ping"},
        "get_statistics": {"method": "GET", "path": "/statistics"},
        "get_subscriptions_subscriberid": {"method": "GET", "path": "/subscriptions/{subscriberID}"},
        "get_teams": {"method": "GET", "path": "/teams"},
        "post_boards": {"method": "POST", "path": "/boards", "write": True},
        "delete_boards_and_blocks": {"method": "DELETE", "path": "/boards-and-blocks", "write": True},
        "patch_boards_and_blocks": {"method": "PATCH", "path": "/boards-and-blocks", "write": True},
        "post_boards_and_blocks": {"method": "POST", "path": "/boards-and-blocks", "write": True},
        "delete_boards_boardid": {"method": "DELETE", "path": "/boards/{boardID}", "write": True},
        "patch_boards_boardid": {"method": "PATCH", "path": "/boards/{boardID}", "write": True},
    },
}


def info():
    return {"number": 166, "name": "focalboard", "repo": REPO,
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


TOOLS = service_tools("focalboard", SERVICE, info=info)
