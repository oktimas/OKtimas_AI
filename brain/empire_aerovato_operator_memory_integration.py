"""Operator Memory integration for OKTIMAS (12135/550) — memory.

Upstream : https://github.com/aerovato/operator-memory
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: The self-improving context engine for coding agents.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12135, 'slug': 'aerovato/operator-memory', 'name': 'Operator Memory', 'license': 'BSD-3-Clause', 'domain': 'memory', 'summary': 'The self-improving context engine for coding agents.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD 3-Clause "New" or "Revised" License'}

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


def is_aerovato_operator_memory_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aerovato_operator_memory_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aerovato_operator_memory_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aerovato_operator_memory_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aerovato_operator_memory_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_aerovato_operator_memory_available",
    "aerovato_operator_memory_get_info",
    "aerovato_operator_memory_memory_add",
    "aerovato_operator_memory_memory_search",
    "aerovato_operator_memory_run",
]
