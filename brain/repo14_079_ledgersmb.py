# -*- coding: utf-8 -*-
"""LedgerSMB — Batch 14, repo #79 (ledgersmb/LedgerSMB).

Upstream: https://github.com/ledgersmb/LedgerSMB  ·  License: **GPL-2.0**


Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `doc/openapi/openapi.json` (inside the clone) —
57 endpoints me se 24 liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **header** (header: LedgerSMB)
Base URL: spec ke `servers` se -> `http://lsmb/erp/api/v0`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/ledgersmb/LedgerSMB"
LICENSE = "GPL-2.0"
DOCS = REPO + "#readme"
CLONE_PATH = r"D:\OKTIMAS_REPOS\ledgersmb__LedgerSMB"
SPEC_EVIDENCE = "doc/openapi/openapi.json"

SERVICE = {
    "name": "ledgersmb",
    "upstream": REPO,
    "license": LICENSE,
    "docs": DOCS,
    "auth": "header",
    "auth_header": "LedgerSMB",
    "base_url": "http://lsmb/erp/api/v0",
    "endpoints": {
        "get_contacts_business_types": {"method": "GET", "path": "/contacts/business-types"},
        "get_contacts_business_types_id": {"method": "GET", "path": "/contacts/business-types/{id}"},
        "get_contacts_sic": {"method": "GET", "path": "/contacts/sic"},
        "get_contacts_sic_id": {"method": "GET", "path": "/contacts/sic/{id}"},
        "get_countries": {"method": "GET", "path": "/countries"},
        "get_countries_id": {"method": "GET", "path": "/countries/{id}"},
        "get_gl_gifi": {"method": "GET", "path": "/gl/gifi"},
        "get_gl_gifi_id": {"method": "GET", "path": "/gl/gifi/{id}"},
        "get_invoices": {"method": "GET", "path": "/invoices"},
        "get_invoices_id": {"method": "GET", "path": "/invoices/{id}"},
        "get_languages": {"method": "GET", "path": "/languages"},
        "get_languages_id": {"method": "GET", "path": "/languages/{id}"},
        "get_menu_nodes": {"method": "GET", "path": "/menu-nodes"},
        "get_orders": {"method": "GET", "path": "/orders"},
        "get_orders_id": {"method": "GET", "path": "/orders/{id}"},
        "get_products_partsgroups": {"method": "GET", "path": "/products/partsgroups"},
        "get_products_partsgroups_id": {"method": "GET", "path": "/products/partsgroups/{id}"},
        "get_products_pricegroups": {"method": "GET", "path": "/products/pricegroups"},
        "post_contacts_business_types": {"method": "POST", "path": "/contacts/business-types", "write": True},
        "delete_contacts_business_types_id": {"method": "DELETE", "path": "/contacts/business-types/{id}", "write": True},
        "patch_contacts_business_types_id": {"method": "PATCH", "path": "/contacts/business-types/{id}", "write": True},
        "put_contacts_business_types_id": {"method": "PUT", "path": "/contacts/business-types/{id}", "write": True},
        "post_contacts_sic": {"method": "POST", "path": "/contacts/sic", "write": True},
        "delete_contacts_sic_id": {"method": "DELETE", "path": "/contacts/sic/{id}", "write": True},
    },
}


def info():
    return {"number": 79, "name": "LedgerSMB", "repo": REPO,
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


TOOLS = service_tools("ledgersmb", SERVICE, info=info)
