# -*- coding: utf-8 -*-
"""OpenESPI-GreenButton-Java — Batch 14, repo #306 (GreenButtonAlliance/OpenESPI-GreenButton-Java).

Upstream: https://github.com/GreenButtonAlliance/OpenESPI-GreenButton-Java  ·  License: **Apache-2.0**


Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `openespi-authserver/docs/openapi.yaml` (inside the clone) —
18 endpoints me se 13 liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **bearer**
Base URL: spec ke `servers` se -> `https://authorization.greenbuttonalliance.org`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/GreenButtonAlliance/OpenESPI-GreenButton-Java"
LICENSE = "Apache-2.0"
DOCS = REPO + "#readme"
CLONE_PATH = r"D:\OKTIMAS_REPOS\GreenButtonAlliance__OpenESPI-GreenButton-Java"
SPEC_EVIDENCE = "openespi-authserver/docs/openapi.yaml"

SERVICE = {
    "name": "openespi_greenbutton_java",
    "upstream": REPO,
    "license": LICENSE,
    "docs": DOCS,
    "auth": "bearer",
    "base_url": "https://authorization.greenbuttonalliance.org",
    "endpoints": {
        "get_admin_oauth2_clients": {"method": "GET", "path": "/admin/oauth2/clients"},
        "get_admin_oauth2_clients_clientid": {"method": "GET", "path": "/admin/oauth2/clients/{clientId}"},
        "get_api_v1_datacustodian_customers_customerid": {"method": "GET", "path": "/api/v1/datacustodian/customers/{customerId}"},
        "get_api_v1_datacustodian_customers_customerid_us": {"method": "GET", "path": "/api/v1/datacustodian/customers/{customerId}/usage-points"},
        "get_api_v1_datacustodian_health": {"method": "GET", "path": "/api/v1/datacustodian/health"},
        "get_userinfo": {"method": "GET", "path": "/userinfo"},
        "get_oauth2_authorize": {"method": "GET", "path": "/oauth2/authorize"},
        "post_admin_oauth2_clients": {"method": "POST", "path": "/admin/oauth2/clients", "write": True},
        "put_admin_oauth2_clients_clientid": {"method": "PUT", "path": "/admin/oauth2/clients/{clientId}", "write": True},
        "delete_admin_oauth2_clients_clientid": {"method": "DELETE", "path": "/admin/oauth2/clients/{clientId}", "write": True},
        "put_admin_oauth2_clients_clientid_status": {"method": "PUT", "path": "/admin/oauth2/clients/{clientId}/status", "write": True},
        "delete_admin_oauth2_clients_clientid_tokens": {"method": "DELETE", "path": "/admin/oauth2/clients/{clientId}/tokens", "write": True},
        "post_admin_oauth2_tokens_revoke": {"method": "POST", "path": "/admin/oauth2/tokens/revoke", "write": True},
    },
}


def info():
    return {"number": 306, "name": "OpenESPI-GreenButton-Java", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "rest",
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": DOCS, "spec_evidence": SPEC_EVIDENCE,
            "endpoints_from_spec": 13,
            "generated_from": "repo's own OpenAPI spec (2026-12-10)",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("openespi_greenbutton_java", SERVICE, info=info)
