"""OCL Web integration for OKTIMAS (2466/550) — clinical-informatics.

Upstream : https://github.com/openconceptlab/oclweb2
License  : MPL-2.0
Tier     : native-offline
Ops      : demo | hl7_parse | fhir_check | dicom_plan | terminology_map

What OKTIMAS does with it: Web UI for the Open Concept Lab.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2466, 'slug': 'openconceptlab/oclweb2', 'name': 'OCL Web', 'license': 'MPL-2.0', 'domain': 'clinical-informatics', 'summary': 'Web UI for the Open Concept Lab.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Mozilla Public License 2.0'}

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


def is_openconceptlab_oclweb2_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openconceptlab_oclweb2_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openconceptlab_oclweb2_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openconceptlab_oclweb2_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openconceptlab_oclweb2_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openconceptlab_oclweb2_available",
    "openconceptlab_oclweb2_get_info",
    "openconceptlab_oclweb2_memory_add",
    "openconceptlab_oclweb2_memory_search",
    "openconceptlab_oclweb2_run",
]
