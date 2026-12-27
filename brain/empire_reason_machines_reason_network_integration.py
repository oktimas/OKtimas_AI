"""Reason Network integration for OKTIMAS (323 · reason-machines/reason-network) — multi-agent.

Upstream : https://github.com/reason-machines/reason-network
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | role_plan | debate_round | consensus_check | turn_budget

What OKTIMAS does with it: Reason Network: your team's coding agents, talking to each other. The engine behind `reason network`. — role plans, debate rounds and consensus checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'reason-machines/reason-network', 'name': 'Reason Network', 'license': 'Apache-2.0', 'domain': 'multi-agent', 'summary': "Reason Network: your team's coding agents, talking to each other. The engine behind `reason network`. — role plans, debate rounds and consensus checks.", 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 323, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/reason-machines/reason-network', 'stars': 1924, 'language': 'Rust', 'size_kb': 4444, 'default_branch': 'main', 'pushed_at': '2026-12-20T03:13:08Z', 'archived': False, 'w2': True, 'num': 10649}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_reason_machines_reason_network_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def reason_machines_reason_network_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def reason_machines_reason_network_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def reason_machines_reason_network_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def reason_machines_reason_network_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_reason_machines_reason_network_available", "reason_machines_reason_network_get_info",
    "reason_machines_reason_network_memory_add", "reason_machines_reason_network_memory_search", "reason_machines_reason_network_run",
]
