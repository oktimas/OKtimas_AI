# -*- coding: utf-8 -*-
"""Safecast API — Batch 14, repo #266 (Safecast/safecastapi).

Upstream: https://github.com/Safecast/safecastapi · License: **unverified**
(audit: `brain/data/batch14_license_check.jsonl` = `no_license_file`; clone me
bhi koi LICENSE/COPYING file nahi mili — 2026-12-16, shallow walk tak. Purane
kisi note me MIT likha tha, magar uska koi proof nahi, is liye yahan
"unverified" hi likha hai. Clean-room client: koi upstream code copy nahi.)

Integration style: **REST**, endpoints clone ke `config/routes.rb` se liye gaye
(2026-12-16, `scripts/repo14_spec_hunt.py`):
    GET  /radiation_index · GET /ingest · GET /airnote/:device_urn
    POST /api/measurements · POST /api/measurements.(:format)

Ye asli JSON API hai (measurements ingest), is liye adapter banta hai.
`/api/measurements` write hai — plan me alag dikhta hai, `approved=True` lazmi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/Safecast/safecastapi"
LICENSE = "unverified"
CLONE_PATH = "D:/OKTIMAS_REPOS/Safecast__safecastapi"
EVIDENCE = "config/routes.rb (6 routes, extracted 2026-12-16)"

SERVICE = {
    "name": "safecast",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://api.safecast.org/",
    "auth": "none",
    "base_url": "https://api.safecast.org",
    "endpoints": {
        "radiation_index": {"method": "GET", "path": "/radiation_index"},
        "airnote": {"method": "GET", "path": "/airnote/{device_urn}"},
        "submit_measurement": {"method": "POST", "path": "/api/measurements",
                              "write": True},
    },
}


def info():
    return {"number": 266, "name": "Safecast API", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "rest",
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": SERVICE["docs"], "endpoint_evidence": EVIDENCE,
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("safecast", SERVICE, info=info)
