"""Koog integration for OKTIMAS (1205/550) — agent-sdk.

Upstream : https://github.com/JetBrains/koog
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | agent_spec | handoff_plan | tool_schema | agent_cost_plan

What OKTIMAS does with it: Kotlin agent framework from JetBrains: typed tools, strategy graphs and durable agent state.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1205, 'slug': 'JetBrains/koog', 'name': 'Koog', 'license': 'Apache-2.0', 'domain': 'agent-sdk', 'summary': 'Kotlin agent framework from JetBrains: typed tools, strategy graphs and durable agent state.', 'extra_ops': ['agent_spec', 'handoff_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE.txt)'}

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


def is_jetbrains_koog_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jetbrains_koog_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jetbrains_koog_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jetbrains_koog_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jetbrains_koog_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jetbrains_koog_available",
    "jetbrains_koog_get_info",
    "jetbrains_koog_memory_add",
    "jetbrains_koog_memory_search",
    "jetbrains_koog_run",
]
