# -*- coding: utf-8 -*-
"""homebox — Batch 14, repo #73 (sysadminsmedia/homebox).

Upstream: https://github.com/sysadminsmedia/homebox  ·  License: **AGPL-3.0**


Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `backend/app/api/static/docs/openapi-3.json` (inside the clone) —
111 endpoints me se 24 liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **header** (header: Authorization)
Base URL: spec ke `servers` se -> `/api`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/sysadminsmedia/homebox"
LICENSE = "AGPL-3.0"
DOCS = REPO + "#readme"
CLONE_PATH = r"D:\OKTIMAS_REPOS\sysadminsmedia__homebox"
SPEC_EVIDENCE = "backend/app/api/static/docs/openapi-3.json"

SERVICE = {
    "name": "homebox",
    "upstream": REPO,
    "license": LICENSE,
    "docs": DOCS,
    "auth": "header",
    "auth_header": "Authorization",
    "base_url": "/api",
    "endpoints": {
        "get_v1_assets_id": {"method": "GET", "path": "/v1/assets/{id}"},
        "get_v1_currencies": {"method": "GET", "path": "/v1/currencies"},
        "get_v1_entities": {"method": "GET", "path": "/v1/entities"},
        "get_v1_entities_export": {"method": "GET", "path": "/v1/entities/export"},
        "get_v1_entities_fields": {"method": "GET", "path": "/v1/entities/fields"},
        "get_v1_entities_fields_values": {"method": "GET", "path": "/v1/entities/fields/values"},
        "get_v1_entities_tree": {"method": "GET", "path": "/v1/entities/tree"},
        "get_v1_entities_id": {"method": "GET", "path": "/v1/entities/{id}"},
        "get_v1_entities_id_attachments_attachment_id": {"method": "GET", "path": "/v1/entities/{id}/attachments/{attachment_id}"},
        "get_v1_entities_id_maintenance": {"method": "GET", "path": "/v1/entities/{id}/maintenance"},
        "get_v1_entities_id_path": {"method": "GET", "path": "/v1/entities/{id}/path"},
        "get_v1_entity_types": {"method": "GET", "path": "/v1/entity-types"},
        "get_v1_group_exports": {"method": "GET", "path": "/v1/group/exports"},
        "get_v1_group_exports_id": {"method": "GET", "path": "/v1/group/exports/{id}"},
        "get_v1_group_exports_id_download": {"method": "GET", "path": "/v1/group/exports/{id}/download"},
        "get_v1_groups": {"method": "GET", "path": "/v1/groups"},
        "get_v1_groups_all": {"method": "GET", "path": "/v1/groups/all"},
        "get_v1_groups_invitations": {"method": "GET", "path": "/v1/groups/invitations"},
        "post_v1_actions_create_missing_thumbnails": {"method": "POST", "path": "/v1/actions/create-missing-thumbnails", "write": True},
        "post_v1_actions_ensure_asset_ids": {"method": "POST", "path": "/v1/actions/ensure-asset-ids", "write": True},
        "post_v1_actions_ensure_import_refs": {"method": "POST", "path": "/v1/actions/ensure-import-refs", "write": True},
        "post_v1_actions_set_primary_photos": {"method": "POST", "path": "/v1/actions/set-primary-photos", "write": True},
        "post_v1_actions_wipe_inventory": {"method": "POST", "path": "/v1/actions/wipe-inventory", "write": True},
        "post_v1_actions_zero_item_time_fields": {"method": "POST", "path": "/v1/actions/zero-item-time-fields", "write": True},
    },
}


def info():
    return {"number": 73, "name": "homebox", "repo": REPO,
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


TOOLS = service_tools("homebox", SERVICE, info=info)
