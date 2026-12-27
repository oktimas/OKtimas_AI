"""open-knowledge integration for OKTIMAS (36/309) — agent-sdk.

Upstream : https://github.com/inkeep/open-knowledge
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | agent_spec | tool_schema | handoff_plan | agent_cost_plan

What OKTIMAS does with it: Open-knowledge (inkeep) — SDK/UI integration planning over the public agent API.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'inkeep/open-knowledge', 'name': 'open-knowledge', 'license': 'GPL-3.0', 'domain': 'agent-sdk', 'summary': 'Open-knowledge (inkeep) — SDK/UI integration planning over the public agent API.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU General Public License v3.0', 'link_status': 'ok', 'user_num': 36, 'list_id': '650b', 'source': 'user list 650b (2026-12-10)', 'flag': '', 'num': 5048, 'url': 'https://github.com/inkeep/open-knowledge'}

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
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_inkeep_open_knowledge_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def inkeep_open_knowledge_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def inkeep_open_knowledge_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def inkeep_open_knowledge_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def inkeep_open_knowledge_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_inkeep_open_knowledge_available", "inkeep_open_knowledge_get_info",
    "inkeep_open_knowledge_memory_add", "inkeep_open_knowledge_memory_search", "inkeep_open_knowledge_run",
]
