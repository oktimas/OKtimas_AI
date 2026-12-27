"""Squidex/demo integration for OKTIMAS (6942/550) — web-framework-misc.

Upstream : https://github.com/Squidex/squidex
License  : MIT
Tier     : native-offline
Ops      : demo | miscweb_plan | service_check | miscweb_budget

What OKTIMAS does with it: Demo (Squidex) — framework plans, route/config checks and bundle budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6942, 'slug': 'Squidex/squidex', 'name': 'Squidex/demo', 'license': 'MIT', 'domain': 'web-framework-misc', 'summary': 'Demo (Squidex) — framework plans, route/config checks and bundle budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_squidex_squidex_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def squidex_squidex_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def squidex_squidex_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def squidex_squidex_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def squidex_squidex_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_squidex_squidex_available",
    "squidex_squidex_get_info",
    "squidex_squidex_memory_add",
    "squidex_squidex_memory_search",
    "squidex_squidex_run",
]
