# -*- coding: utf-8 -*-
"""Wildbook — Batch 14, repo #261 (WildMeOrg/Wildbook).

Upstream: https://github.com/WildMeOrg/Wildbook  ·  License: **GPL-2.0**


Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `src/main/resources/openapi.yaml` (inside the clone) —
41 endpoints me se 24 liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **bearer**
Base URL: spec ke `servers` se -> `http://localhost:8080`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/WildMeOrg/Wildbook"
LICENSE = "GPL-2.0"
DOCS = REPO + "#readme"
CLONE_PATH = r"D:\OKTIMAS_REPOS\WildMeOrg__Wildbook"
SPEC_EVIDENCE = "src/main/resources/openapi.yaml"

SERVICE = {
    "name": "wildbook",
    "upstream": REPO,
    "license": LICENSE,
    "docs": DOCS,
    "auth": "bearer",
    "base_url": "http://localhost:8080",
    "endpoints": {
        "get_api_v3_login": {"method": "GET", "path": "/api/v3/login"},
        "get_api_v3_logout": {"method": "GET", "path": "/api/v3/logout"},
        "get_api_v3_user": {"method": "GET", "path": "/api/v3/user"},
        "get_api_v3_user_uuid": {"method": "GET", "path": "/api/v3/user/{uuid}"},
        "get_api_v3_home": {"method": "GET", "path": "/api/v3/home"},
        "get_api_v3_encounters_encounterid": {"method": "GET", "path": "/api/v3/encounters/{encounterId}"},
        "get_api_v3_individuals_individualid": {"method": "GET", "path": "/api/v3/individuals/{individualId}"},
        "get_api_v3_occurrences_occurrenceid": {"method": "GET", "path": "/api/v3/occurrences/{occurrenceId}"},
        "get_api_v3_annotations_annotationid": {"method": "GET", "path": "/api/v3/annotations/{annotationId}"},
        "get_api_v3_media_assets_assetid": {"method": "GET", "path": "/api/v3/media-assets/{assetId}"},
        "get_api_v3_projects": {"method": "GET", "path": "/api/v3/projects"},
        "get_api_v3_projects_projectid": {"method": "GET", "path": "/api/v3/projects/{projectId}"},
        "get_api_v3_search_searchqueryid": {"method": "GET", "path": "/api/v3/search/{searchQueryId}"},
        "get_api_v3_bulk_import_taskid": {"method": "GET", "path": "/api/v3/bulk-import/{taskId}"},
        "get_api_v3_bulk_export_exportid": {"method": "GET", "path": "/api/v3/bulk-export/{exportId}"},
        "get_api_v3_docs": {"method": "GET", "path": "/api/v3/docs"},
        "get_api_v3_docs_openapi_yaml": {"method": "GET", "path": "/api/v3/docs/openapi.yaml"},
        "get_api_v3_site_settings": {"method": "GET", "path": "/api/v3/site-settings"},
        "post_api_v3_login": {"method": "POST", "path": "/api/v3/login", "write": True},
        "post_api_v3_logout": {"method": "POST", "path": "/api/v3/logout", "write": True},
        "post_api_v3_encounters": {"method": "POST", "path": "/api/v3/encounters", "write": True},
        "patch_api_v3_encounters_encounterid": {"method": "PATCH", "path": "/api/v3/encounters/{encounterId}", "write": True},
        "post_api_v3_individuals": {"method": "POST", "path": "/api/v3/individuals", "write": True},
        "post_api_v3_occurrences": {"method": "POST", "path": "/api/v3/occurrences", "write": True},
    },
}


def info():
    return {"number": 261, "name": "Wildbook", "repo": REPO,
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


TOOLS = service_tools("wildbook", SERVICE, info=info)
