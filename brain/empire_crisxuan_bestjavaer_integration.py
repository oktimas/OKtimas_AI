"""bestJavaer integration for OKTIMAS (9700/550) — e-commerce.

Upstream : https://github.com/crisxuan/bestJavaer
License  : CC-BY-SA-4.0
Tier     : native-offline
Ops      : demo | store_plan | store_catalog_check | store_budget

What OKTIMAS does with it: bestJavaer (crisxuan) — storefront plans, catalog checks and order budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9700, 'slug': 'crisxuan/bestJavaer', 'name': 'bestJavaer', 'license': 'CC-BY-SA-4.0', 'domain': 'e-commerce', 'summary': 'bestJavaer (crisxuan) — storefront plans, catalog checks and order budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Creative Commons Attribution Share Alike 4.0 International'}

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


def is_crisxuan_bestjavaer_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def crisxuan_bestjavaer_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def crisxuan_bestjavaer_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def crisxuan_bestjavaer_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def crisxuan_bestjavaer_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_crisxuan_bestjavaer_available",
    "crisxuan_bestjavaer_get_info",
    "crisxuan_bestjavaer_memory_add",
    "crisxuan_bestjavaer_memory_search",
    "crisxuan_bestjavaer_run",
]
