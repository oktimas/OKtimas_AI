"""hapi fhir jpaserver starter integration for OKTIMAS (3530/550) — clinical-informatics.

Upstream : https://github.com/hapifhir/hapi-fhir-jpaserver-starter
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | hl7_parse | fhir_check | dicom_plan | terminology_map

What OKTIMAS does with it: hapi fhir jpaserver starter

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3530, 'slug': 'hapifhir/hapi-fhir-jpaserver-starter', 'name': 'hapi fhir jpaserver starter', 'license': 'Apache-2.0', 'domain': 'clinical-informatics', 'summary': 'hapi fhir jpaserver starter', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": "https://github.com/" + SLUG,
    "license": SPEC["license"],
    "domain": SPEC["domain"],
    "tier": "native-offline",
    "offline": True,
    "available": True,
    "ops": _er.ops_of(SPEC),
    "summary": SPEC["summary"],
    "memory_namespace": SLUG_ID,
    "link_status": SPEC.get("link_status", "unchecked"),
    "license_verified": SPEC.get("license_verified", False),
    "license_detail": SPEC.get("license_detail", ""),
}


def is_hapifhir_hapi_fhir_jpaserver_starter_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hapifhir_hapi_fhir_jpaserver_starter_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hapifhir_hapi_fhir_jpaserver_starter_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hapifhir_hapi_fhir_jpaserver_starter_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hapifhir_hapi_fhir_jpaserver_starter_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hapifhir_hapi_fhir_jpaserver_starter_available",
    "hapifhir_hapi_fhir_jpaserver_starter_get_info",
    "hapifhir_hapi_fhir_jpaserver_starter_memory_add",
    "hapifhir_hapi_fhir_jpaserver_starter_memory_search",
    "hapifhir_hapi_fhir_jpaserver_starter_run",
]
