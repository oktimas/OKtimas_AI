"""Grandet integration for OKTIMAS (302 · hanzohanzhe/Grandet) — ai-gateway.

Upstream : https://github.com/hanzohanzhe/Grandet
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | route_model | fallback_plan | cost_estimate | gateway_rate_plan

What OKTIMAS does with it: Find the cheapest API for any model and connect it from your AI agent: Grandet Skill and an anonymous MCP server, backed by listed prices from 1,800+ official, inference and relay… — planning, validation and estimation over the public contract.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'hanzohanzhe/Grandet', 'name': 'Grandet', 'license': 'AGPL-3.0', 'domain': 'ai-gateway', 'summary': 'Find the cheapest API for any model and connect it from your AI agent: Grandet Skill and an anonymous MCP server, backed by listed prices from 1,800+ official, inference and relay… — planning, validation and estimation over the public contract.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU Affero GPL v3', 'link_status': 'ok', 'user_num': 302, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/hanzohanzhe/Grandet', 'stars': 2039, 'language': 'JavaScript', 'size_kb': 10393, 'default_branch': 'main', 'pushed_at': '2026-11-07T20:59:58Z', 'archived': False, 'w2': True, 'num': 10630}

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


def is_hanzohanzhe_grandet_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hanzohanzhe_grandet_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hanzohanzhe_grandet_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hanzohanzhe_grandet_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hanzohanzhe_grandet_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_hanzohanzhe_grandet_available", "hanzohanzhe_grandet_get_info",
    "hanzohanzhe_grandet_memory_add", "hanzohanzhe_grandet_memory_search", "hanzohanzhe_grandet_run",
]
