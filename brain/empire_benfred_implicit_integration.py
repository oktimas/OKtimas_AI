"""implicit integration for OKTIMAS (8396/550) — recommender-systems.

Upstream : https://github.com/benfred/implicit
License  : MIT
Tier     : native-offline
Ops      : demo | rec_plan | rec_quality_check | rec_serving_budget | rec_feature_matrix

What OKTIMAS does with it: implicit (benfred) — recommender plan, leakage/cold-start check and serving budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8396, 'slug': 'benfred/implicit', 'name': 'implicit', 'license': 'MIT', 'domain': 'recommender-systems', 'summary': 'implicit (benfred) — recommender plan, leakage/cold-start check and serving budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_benfred_implicit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def benfred_implicit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def benfred_implicit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def benfred_implicit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def benfred_implicit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_benfred_implicit_available",
    "benfred_implicit_get_info",
    "benfred_implicit_memory_add",
    "benfred_implicit_memory_search",
    "benfred_implicit_run",
]
