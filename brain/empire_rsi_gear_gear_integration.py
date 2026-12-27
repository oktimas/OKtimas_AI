"""Gear integration for OKTIMAS (3663/550) — self-improvement.

Upstream : https://github.com/rsi-gear/gear
License  : MIT
Tier     : native-offline
Ops      : demo | islands | mutations | fitness_gate | score | compress

What OKTIMAS does with it: Toolkits for Recursive Self-improvement (RSI). A unified modular framework for harness, model, and training data evolution.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3663, 'slug': 'rsi-gear/gear', 'name': 'Gear', 'license': 'MIT', 'domain': 'self-improvement', 'summary': 'Toolkits for Recursive Self-improvement (RSI). A unified modular framework for harness, model, and training data evolution.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_rsi_gear_gear_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def rsi_gear_gear_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def rsi_gear_gear_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def rsi_gear_gear_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def rsi_gear_gear_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_rsi_gear_gear_available",
    "rsi_gear_gear_get_info",
    "rsi_gear_gear_memory_add",
    "rsi_gear_gear_memory_search",
    "rsi_gear_gear_run",
]
