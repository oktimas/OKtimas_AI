"""Ghidra Rpc integration for OKTIMAS (3892/550) — prompt-optimization.

Upstream : https://github.com/cellebrite-labs/ghidra-rpc
License  : unverified
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: A Ghidra agentic reverse engineering skill.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3892, 'slug': 'cellebrite-labs/ghidra-rpc', 'name': 'Ghidra Rpc', 'license': 'unverified', 'domain': 'prompt-optimization', 'summary': 'A Ghidra agentic reverse engineering skill.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_cellebrite_labs_ghidra_rpc_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cellebrite_labs_ghidra_rpc_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cellebrite_labs_ghidra_rpc_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cellebrite_labs_ghidra_rpc_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cellebrite_labs_ghidra_rpc_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cellebrite_labs_ghidra_rpc_available",
    "cellebrite_labs_ghidra_rpc_get_info",
    "cellebrite_labs_ghidra_rpc_memory_add",
    "cellebrite_labs_ghidra_rpc_memory_search",
    "cellebrite_labs_ghidra_rpc_run",
]
