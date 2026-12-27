"""Proma integration for OKTIMAS (64 · proma-ai/Proma) — agent-sdk.

Upstream : https://github.com/proma-ai/Proma
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | agent_spec | tool_schema | handoff_plan | agent_cost_plan

What OKTIMAS does with it: Proma brings a seamless general-purpose Agent experience to your workflow. Built for 100× professionals and the proactive Agent era — agent spec, tool schema and handoff planning.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'proma-ai/Proma', 'name': 'Proma', 'license': 'AGPL-3.0', 'domain': 'agent-sdk', 'summary': 'Proma brings a seamless general-purpose Agent experience to your workflow. Built for 100× professionals and the proactive Agent era — agent spec, tool schema and handoff planning.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0', 'link_status': 'ok', 'user_num': 64, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/proma-ai/Proma', 'stars': 2254, 'language': 'TypeScript', 'size_kb': 24458, 'default_branch': 'main', 'pushed_at': '2026-09-26T04:00:02Z', 'archived': False, 'w2': True, 'num': 10408}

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


def is_proma_ai_proma_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def proma_ai_proma_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def proma_ai_proma_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def proma_ai_proma_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def proma_ai_proma_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_proma_ai_proma_available", "proma_ai_proma_get_info",
    "proma_ai_proma_memory_add", "proma_ai_proma_memory_search", "proma_ai_proma_run",
]
