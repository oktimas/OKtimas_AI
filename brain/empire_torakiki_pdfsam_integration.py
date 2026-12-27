"""pdfsam integration for OKTIMAS (4218/550) — pdf-tooling.

Upstream : https://github.com/torakiki/pdfsam
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | pdf_plan | pdf_structure_check | pdf_budget

What OKTIMAS does with it: pdfsam (torakiki) — PDF pipeline plans, structure checks and page/asset budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4218, 'slug': 'torakiki/pdfsam', 'name': 'pdfsam', 'license': 'AGPL-3.0', 'domain': 'pdf-tooling', 'summary': 'pdfsam (torakiki) — PDF pipeline plans, structure checks and page/asset budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_torakiki_pdfsam_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def torakiki_pdfsam_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def torakiki_pdfsam_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def torakiki_pdfsam_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def torakiki_pdfsam_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_torakiki_pdfsam_available",
    "torakiki_pdfsam_get_info",
    "torakiki_pdfsam_memory_add",
    "torakiki_pdfsam_memory_search",
    "torakiki_pdfsam_run",
]
