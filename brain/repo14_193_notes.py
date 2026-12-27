# -*- coding: utf-8 -*-
"""Notes — Batch 14, repo #193 (TriliumNext/Notes).

Upstream: https://github.com/TriliumNext/Notes  ·  License: **AGPL-3.0**


Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `apps/server/src/assets/openapi.json` (inside the clone) —
42 endpoints me se 24 liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **header** (header: trilium-cred)
Base URL: spec ke `servers` se -> `http://localhost:8080`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/TriliumNext/Notes"
LICENSE = "AGPL-3.0"
DOCS = REPO + "#readme"
CLONE_PATH = r"D:\OKTIMAS_REPOS\triliumnext__notes"
SPEC_EVIDENCE = "apps/server/src/assets/openapi.json"

SERVICE = {
    "name": "notes",
    "upstream": REPO,
    "license": LICENSE,
    "docs": DOCS,
    "auth": "header",
    "auth_header": "trilium-cred",
    "base_url": "http://localhost:8080",
    "endpoints": {
        "get_api_setup_sync_seed": {"method": "GET", "path": "/api/setup/sync-seed"},
        "get_api_app_info": {"method": "GET", "path": "/api/app-info"},
        "get_api_llm_embeddings_similar_noteid": {"method": "GET", "path": "/api/llm/embeddings/similar/{noteId}"},
        "get_api_llm_embeddings_providers": {"method": "GET", "path": "/api/llm/embeddings/providers"},
        "get_api_llm_embeddings_queue_status": {"method": "GET", "path": "/api/llm/embeddings/queue-status"},
        "get_api_llm_embeddings_stats": {"method": "GET", "path": "/api/llm/embeddings/stats"},
        "get_api_llm_embeddings_failed": {"method": "GET", "path": "/api/llm/embeddings/failed"},
        "get_api_llm_embeddings_index_rebuild_status": {"method": "GET", "path": "/api/llm/embeddings/index-rebuild-status"},
        "get_api_llm_sessions": {"method": "GET", "path": "/api/llm/sessions"},
        "get_api_llm_sessions_sessionid": {"method": "GET", "path": "/api/llm/sessions/{sessionId}"},
        "get_api_llm_indexes_stats": {"method": "GET", "path": "/api/llm/indexes/stats"},
        "get_api_llm_indexes_failed": {"method": "GET", "path": "/api/llm/indexes/failed"},
        "get_api_llm_indexes_notes_similar": {"method": "GET", "path": "/api/llm/indexes/notes/similar"},
        "get_api_llm_indexes_context": {"method": "GET", "path": "/api/llm/indexes/context"},
        "get_api_notes_noteid": {"method": "GET", "path": "/api/notes/{noteId}"},
        "get_api_notes_noteid_blob": {"method": "GET", "path": "/api/notes/{noteId}/blob"},
        "get_api_notes_noteid_metadata": {"method": "GET", "path": "/api/notes/{noteId}/metadata"},
        "get_api_llm_providers_ollama_models": {"method": "GET", "path": "/api/llm/providers/ollama/models"},
        "post_api_anthropic_models": {"method": "POST", "path": "/api/anthropic/models", "write": True},
        "delete_api_branches_branchid": {"method": "DELETE", "path": "/api/branches/{branchId}", "write": True},
        "post_api_llm_embeddings_search": {"method": "POST", "path": "/api/llm/embeddings/search", "write": True},
        "patch_api_llm_embeddings_providers_providerid": {"method": "PATCH", "path": "/api/llm/embeddings/providers/{providerId}", "write": True},
        "post_api_llm_embeddings_reprocess": {"method": "POST", "path": "/api/llm/embeddings/reprocess", "write": True},
        "post_api_llm_embeddings_retry_noteid": {"method": "POST", "path": "/api/llm/embeddings/retry/{noteId}", "write": True},
    },
}


def info():
    return {"number": 193, "name": "Notes", "repo": REPO,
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


TOOLS = service_tools("notes", SERVICE, info=info)
