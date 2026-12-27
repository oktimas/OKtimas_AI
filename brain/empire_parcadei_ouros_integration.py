"""Ouros integration for OKTIMAS (6320/550) — world-model.

Upstream : https://github.com/parcadei/ouros
License  : MIT
Tier     : native-offline
Ops      : demo | rollout | mcts | compare

What OKTIMAS does with it: A sandboxed Python runtime for AI agents, written in Rust.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6320, 'slug': 'parcadei/ouros', 'name': 'Ouros', 'license': 'MIT', 'domain': 'world-model', 'summary': 'A sandboxed Python runtime for AI agents, written in Rust.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_parcadei_ouros_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def parcadei_ouros_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def parcadei_ouros_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def parcadei_ouros_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def parcadei_ouros_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_parcadei_ouros_available",
    "parcadei_ouros_get_info",
    "parcadei_ouros_memory_add",
    "parcadei_ouros_memory_search",
    "parcadei_ouros_run",
]
