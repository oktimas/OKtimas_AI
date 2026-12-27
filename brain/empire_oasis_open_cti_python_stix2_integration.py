"""oasis-open/cti-python-stix2 integration for OKTIMAS (8784/550) — threat-intel.

Upstream : https://github.com/oasis-open/cti-python-stix2
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | ti_feed_plan | ti_object_check | ti_retention_budget | ti_sharing_matrix

What OKTIMAS does with it: cti-python-stix2 (oasis-open) — intel feed plans, object/stix checks and sharing/retention budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8784, 'slug': 'oasis-open/cti-python-stix2', 'name': 'oasis-open/cti-python-stix2', 'license': 'BSD-3-Clause', 'domain': 'threat-intel', 'summary': 'cti-python-stix2 (oasis-open) — intel feed plans, object/stix checks and sharing/retention budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_oasis_open_cti_python_stix2_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def oasis_open_cti_python_stix2_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def oasis_open_cti_python_stix2_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def oasis_open_cti_python_stix2_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def oasis_open_cti_python_stix2_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_oasis_open_cti_python_stix2_available",
    "oasis_open_cti_python_stix2_get_info",
    "oasis_open_cti_python_stix2_memory_add",
    "oasis_open_cti_python_stix2_memory_search",
    "oasis_open_cti_python_stix2_run",
]
