"""pynetdicom integration for OKTIMAS (3535/550) — clinical-informatics.

Upstream : https://github.com/pydicom/pynetdicom
License  : MIT
Tier     : native-offline
Ops      : demo | hl7_parse | fhir_check | dicom_plan | terminology_map

What OKTIMAS does with it: A Python implementation of the DICOM networking protocol

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3535, 'slug': 'pydicom/pynetdicom', 'name': 'pynetdicom', 'license': 'MIT', 'domain': 'clinical-informatics', 'summary': 'A Python implementation of the DICOM networking protocol', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENCE)'}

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


def is_pydicom_pynetdicom_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pydicom_pynetdicom_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pydicom_pynetdicom_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pydicom_pynetdicom_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pydicom_pynetdicom_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pydicom_pynetdicom_available",
    "pydicom_pynetdicom_get_info",
    "pydicom_pynetdicom_memory_add",
    "pydicom_pynetdicom_memory_search",
    "pydicom_pynetdicom_run",
]
