"""openIMIS Backend integration for OKTIMAS (2473/550) — clinical-informatics.

Upstream : https://github.com/openimis/openimis-be_py
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | hl7_parse | fhir_check | dicom_plan | terminology_map

What OKTIMAS does with it: Health-insurance management backend.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2473, 'slug': 'openimis/openimis-be_py', 'name': 'openIMIS Backend', 'license': 'NOASSERTION', 'domain': 'clinical-informatics', 'summary': 'Health-insurance management backend.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: Other'}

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


def is_openimis_openimis_be_py_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openimis_openimis_be_py_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openimis_openimis_be_py_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openimis_openimis_be_py_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openimis_openimis_be_py_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openimis_openimis_be_py_available",
    "openimis_openimis_be_py_get_info",
    "openimis_openimis_be_py_memory_add",
    "openimis_openimis_be_py_memory_search",
    "openimis_openimis_be_py_run",
]
