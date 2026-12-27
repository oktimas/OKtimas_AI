"""actix/demo integration for OKTIMAS (6927/550) — web-framework-rust.

Upstream : https://github.com/actix/actix
License  : unverified
Tier     : native-offline
Ops      : demo | rustweb_plan | extractor_check | rustweb_budget

What OKTIMAS does with it: Demo (actix) — Rust service plans, handler/config checks and binary budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6927, 'slug': 'actix/actix', 'name': 'actix/demo', 'license': 'unverified', 'domain': 'web-framework-rust', 'summary': 'Demo (actix) — Rust service plans, handler/config checks and binary budgets.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_actix_actix_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def actix_actix_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def actix_actix_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def actix_actix_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def actix_actix_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_actix_actix_available",
    "actix_actix_get_info",
    "actix_actix_memory_add",
    "actix_actix_memory_search",
    "actix_actix_run",
]
