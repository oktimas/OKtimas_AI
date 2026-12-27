"""Clawflows integration for OKTIMAS (478 · nikilster/clawflows) — agent-workflow.

Upstream : https://github.com/nikilster/clawflows
License  : unverified (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | spec_plan | acceptance_check | iteration_plan | agent_cost_plan

What OKTIMAS does with it: Superpowers for your Openclaw. Powerful prebuilt agent workflows. — spec plans, acceptance checks and iteration budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'nikilster/clawflows', 'name': 'Clawflows', 'license': 'unverified', 'domain': 'agent-workflow', 'summary': 'Superpowers for your Openclaw. Powerful prebuilt agent workflows. — spec plans, acceptance checks and iteration budgets.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'no licence metadata and no LICENSE file', 'link_status': 'unknown', 'user_num': 478, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/nikilster/clawflows', 'stars': 1729, 'language': 'Shell', 'size_kb': 2831, 'default_branch': 'main', 'pushed_at': '2026-11-30T00:58:08Z', 'archived': False, 'w2': True, 'num': 10799}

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


def is_nikilster_clawflows_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nikilster_clawflows_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nikilster_clawflows_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nikilster_clawflows_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nikilster_clawflows_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_nikilster_clawflows_available", "nikilster_clawflows_get_info",
    "nikilster_clawflows_memory_add", "nikilster_clawflows_memory_search", "nikilster_clawflows_run",
]
