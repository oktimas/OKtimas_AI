"""Recall Loom integration for OKTIMAS (6055/550) — memory.

Upstream : https://github.com/Frappucc1no/recall-loom
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: Project memory for long-running AI work across agents, models, and sessions. Keep context, decisions, progress, and next steps in local project files.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6055, 'slug': 'Frappucc1no/recall-loom', 'name': 'Recall Loom', 'license': 'Apache-2.0', 'domain': 'memory', 'summary': 'Project memory for long-running AI work across agents, models, and sessions. Keep context, decisions, progress, and next steps in local project files.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_frappucc1no_recall_loom_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def frappucc1no_recall_loom_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def frappucc1no_recall_loom_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def frappucc1no_recall_loom_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def frappucc1no_recall_loom_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_frappucc1no_recall_loom_available",
    "frappucc1no_recall_loom_get_info",
    "frappucc1no_recall_loom_memory_add",
    "frappucc1no_recall_loom_memory_search",
    "frappucc1no_recall_loom_run",
]
