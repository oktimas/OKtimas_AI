"""Sardine integration for OKTIMAS (4905/550) — daw-audio.

Upstream : https://github.com/Bubobubobubobubo/Sardine
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | session_plan | latency_budget | plugin_check

What OKTIMAS does with it: Sardine (Bubobubobubobubo) — session routing plans, latency budgets and plugin compatibility checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4905, 'slug': 'Bubobubobubobubo/Sardine', 'name': 'Sardine', 'license': 'GPL-3.0', 'domain': 'daw-audio', 'summary': 'Sardine (Bubobubobubobubo) — session routing plans, latency budgets and plugin compatibility checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE.txt)'}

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


def is_bubobubobubobubo_sardine_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def bubobubobubobubo_sardine_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def bubobubobubobubo_sardine_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def bubobubobubobubo_sardine_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def bubobubobubobubo_sardine_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_bubobubobubobubo_sardine_available",
    "bubobubobubobubo_sardine_get_info",
    "bubobubobubobubo_sardine_memory_add",
    "bubobubobubobubo_sardine_memory_search",
    "bubobubobubobubo_sardine_run",
]
