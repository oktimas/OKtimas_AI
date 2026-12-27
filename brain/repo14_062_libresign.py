# -*- coding: utf-8 -*-
"""libresign — Batch 14, repo #62 (LibreSign/libresign).

Upstream: https://github.com/LibreSign/libresign  ·  License: **AGPL-3.0**


Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `openapi-full.json` (inside the clone) —
100 endpoints me se 24 liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **bearer**
Base URL: spec ke `servers` se -> `http://localhost:8080`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/LibreSign/libresign"
LICENSE = "AGPL-3.0"
DOCS = REPO + "#readme"
CLONE_PATH = r"D:\OKTIMAS_REPOS\libresign__libresign"
SPEC_EVIDENCE = "openapi-full.json"

SERVICE = {
    "name": "libresign",
    "upstream": REPO,
    "license": LICENSE,
    "docs": DOCS,
    "auth": "bearer",
    "base_url": "http://localhost:8080",
    "endpoints": {
        "get_index_php_apps_libresign_certificate_policy_": {"method": "GET", "path": "/index.php/apps/libresign/certificate-policy.pdf"},
        "get_index_php_apps_libresign_crl_libresign_insta": {"method": "GET", "path": "/index.php/apps/libresign/crl/libresign_{instanceId}_{generation}_{engineType}.crl"},
        "get_index_php_apps_libresign_crl_check_serialnum": {"method": "GET", "path": "/index.php/apps/libresign/crl/check/{serialNumber}"},
        "get_ocs_v2_php_apps_libresign_api_apiversion_acc": {"method": "GET", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/account/me"},
        "get_ocs_v2_php_apps_libresign_api_apiversion_fil": {"method": "GET", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/file/validate/uuid/{uuid}"},
        "get_ocs_v2_php_apps_libresign_api_apiversion_fil_2": {"method": "GET", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/file/validate/file_id/{fileId}"},
        "get_ocs_v2_php_apps_libresign_api_apiversion_fil_3": {"method": "GET", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/file/list"},
        "get_ocs_v2_php_apps_libresign_api_apiversion_fil_4": {"method": "GET", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/file/thumbnail/{nodeId}"},
        "get_ocs_v2_php_apps_libresign_api_apiversion_fil_5": {"method": "GET", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/file/thumbnail/file_id/{fileId}"},
        "get_ocs_v2_php_apps_libresign_api_apiversion_fil_6": {"method": "GET", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/file/progress/{uuid}"},
        "get_ocs_v2_php_apps_libresign_api_apiversion_foo": {"method": "GET", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/footer-template"},
        "get_ocs_v2_php_apps_libresign_api_apiversion_id_": {"method": "GET", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/id-docs"},
        "get_ocs_v2_php_apps_libresign_api_apiversion_id__2": {"method": "GET", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/id-docs/approval/list"},
        "get_ocs_v2_php_apps_libresign_api_apiversion_ide": {"method": "GET", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/identify-account/search"},
        "get_ocs_v2_php_apps_libresign_api_apiversion_not": {"method": "GET", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/notify/status"},
        "get_ocs_v2_php_apps_libresign_api_apiversion_pol": {"method": "GET", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/policies/effective"},
        "get_ocs_v2_php_apps_libresign_api_apiversion_pol_2": {"method": "GET", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/policies/group/{groupId}/{policyKey}"},
        "get_ocs_v2_php_apps_libresign_api_apiversion_pol_3": {"method": "GET", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/policies/by-policy/group/{policyKey}"},
        "post_ocs_v2_php_apps_libresign_api_apiversion_ac": {"method": "POST", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/account/create/{uuid}", "write": True},
        "post_ocs_v2_php_apps_libresign_api_apiversion_ac_2": {"method": "POST", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/account/signature", "write": True},
        "patch_ocs_v2_php_apps_libresign_api_apiversion_a": {"method": "PATCH", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/account/settings", "write": True},
        "delete_ocs_v2_php_apps_libresign_api_apiversion_": {"method": "DELETE", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/account/pfx", "write": True},
        "post_ocs_v2_php_apps_libresign_api_apiversion_ac_3": {"method": "POST", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/account/pfx", "write": True},
        "patch_ocs_v2_php_apps_libresign_api_apiversion_a_2": {"method": "PATCH", "path": "/ocs/v2.php/apps/libresign/api/{apiVersion}/account/pfx", "write": True},
    },
}


def info():
    return {"number": 62, "name": "libresign", "repo": REPO,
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


TOOLS = service_tools("libresign", SERVICE, info=info)
