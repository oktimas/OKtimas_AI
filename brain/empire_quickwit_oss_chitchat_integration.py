"""chitchat integration for OKTIMAS (8144/550) — search-engine.

Upstream : https://github.com/quickwit-oss/chitchat
License  : MIT
Tier     : native-offline
Ops      : demo | se_index_plan | se_index_check | se_index_budget | se_query_matrix

What OKTIMAS does with it: chitchat (quickwit-oss) — index plan, query matrix and shard budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8144, 'slug': 'quickwit-oss/chitchat', 'name': 'chitchat', 'license': 'MIT', 'domain': 'search-engine', 'summary': 'chitchat (quickwit-oss) — index plan, query matrix and shard budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_quickwit_oss_chitchat_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def quickwit_oss_chitchat_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def quickwit_oss_chitchat_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def quickwit_oss_chitchat_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def quickwit_oss_chitchat_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_quickwit_oss_chitchat_available",
    "quickwit_oss_chitchat_get_info",
    "quickwit_oss_chitchat_memory_add",
    "quickwit_oss_chitchat_memory_search",
    "quickwit_oss_chitchat_run",
]
