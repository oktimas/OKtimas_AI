# -*- coding: utf-8 -*-
"""ejbca-ce — Batch 14, repo #65 (Keyfactor/ejbca-ce).

Upstream: https://github.com/Keyfactor/ejbca-ce  ·  License: **LGPL-2.1**


Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `modules/ejbca-rest-api/resources/openapi.json` (inside the clone) —
88 endpoints me se 24 liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **none**
Base URL: spec ke `servers` se -> `/ejbca/ejbca-rest-api`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/Keyfactor/ejbca-ce"
LICENSE = "LGPL-2.1"
DOCS = REPO + "#readme"
CLONE_PATH = r"D:\OKTIMAS_REPOS\Keyfactor__ejbca-ce"
SPEC_EVIDENCE = "modules/ejbca-rest-api/resources/openapi.json"

SERVICE = {
    "name": "ejbca_ce",
    "upstream": REPO,
    "license": LICENSE,
    "docs": DOCS,
    "auth": "none",
    "base_url": "/ejbca/ejbca-rest-api",
    "endpoints": {
        "get_etsi_v1_certificate_status": {"method": "GET", "path": "/etsi/v1/certificate/status"},
        "get_etsi_v1_endentity_status": {"method": "GET", "path": "/etsi/v1/endentity/status"},
        "get_etsi_v1_endentity_its_canonicalid": {"method": "GET", "path": "/etsi/v1/endentity/{its_canonicalId}"},
        "get_directory": {"method": "GET", "path": "/directory"},
        "get_newnonce": {"method": "GET", "path": "/newNonce"},
        "get_renewalinfo_uniqueidentifier": {"method": "GET", "path": "/renewalInfo/{uniqueIdentifier}"},
        "get_v1_approval_request_id": {"method": "GET", "path": "/v1/approval/{request_id}"},
        "get_v1_approval_request_id_status": {"method": "GET", "path": "/v1/approval/{request_id}/status"},
        "get_v1_approval_status": {"method": "GET", "path": "/v1/approval/status"},
        "get_v1_ca_management_status": {"method": "GET", "path": "/v1/ca_management/status"},
        "get_v1_ca_subject_dn_certificate_download": {"method": "GET", "path": "/v1/ca/{subject_dn}/certificate/download"},
        "get_v1_ca_issuer_dn_getlatestcrl": {"method": "GET", "path": "/v1/ca/{issuer_dn}/getLatestCrl"},
        "get_v1_ca": {"method": "GET", "path": "/v1/ca"},
        "get_v1_ca_status": {"method": "GET", "path": "/v1/ca/status"},
        "get_v1_certificate_expire": {"method": "GET", "path": "/v1/certificate/expire"},
        "get_v1_certificate_issuer_dn_certificate_serial_": {"method": "GET", "path": "/v1/certificate/{issuer_dn}/{certificate_serial_number}/revocationstatus"},
        "get_v1_certificate_status": {"method": "GET", "path": "/v1/certificate/status"},
        "get_v2_certificate_count": {"method": "GET", "path": "/v2/certificate/count"},
        "post_etsi_v1_certificate_ecacertificateid_valida": {"method": "POST", "path": "/etsi/v1/certificate/{ecacertificateid}/validate", "write": True},
        "post_etsi_v1_certificate_ecacertificateid_enroll": {"method": "POST", "path": "/etsi/v1/certificate/{ecacertificateid}/enroll", "write": True},
        "delete_etsi_v1_endentity_its_name": {"method": "DELETE", "path": "/etsi/v1/endentity/{its_name}", "write": True},
        "put_etsi_v1_endentity_its_name_edit": {"method": "PUT", "path": "/etsi/v1/endentity/{its_name}/edit", "write": True},
        "post_etsi_v1_endentity_register_its": {"method": "POST", "path": "/etsi/v1/endentity/register-its", "write": True},
        "put_etsi_v1_endentity_its_name_revoke": {"method": "PUT", "path": "/etsi/v1/endentity/{its_name}/revoke", "write": True},
    },
}


def info():
    return {"number": 65, "name": "ejbca-ce", "repo": REPO,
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


TOOLS = service_tools("ejbca_ce", SERVICE, info=info)
