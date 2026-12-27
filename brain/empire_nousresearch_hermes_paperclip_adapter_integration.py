"""Hermes Paperclip Adapter integration for OKTIMAS (164 · NousResearch/hermes-paperclip-adapter) — agent-workflow.

Upstream : https://github.com/NousResearch/hermes-paperclip-adapter
License  : MIT
Tier     : native-offline
Ops      : demo | spec_plan | acceptance_check | iteration_plan | agent_cost_plan

What OKTIMAS does with it: Paperclip adapter for Hermes Agent — run Hermes as a managed employee in a Paperclip company — spec plans, acceptance checks and iteration budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'NousResearch/hermes-paperclip-adapter', 'name': 'Hermes Paperclip Adapter', 'license': 'MIT', 'domain': 'agent-workflow', 'summary': 'Paperclip adapter for Hermes Agent — run Hermes as a managed employee in a Paperclip company — spec plans, acceptance checks and iteration budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 164, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/NousResearch/hermes-paperclip-adapter', 'stars': 2130, 'language': 'TypeScript', 'size_kb': 50, 'default_branch': 'main', 'pushed_at': '2026-04-04T05:44:23Z', 'archived': False, 'w2': True, 'num': 10497}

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


def is_nousresearch_hermes_paperclip_adapter_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nousresearch_hermes_paperclip_adapter_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nousresearch_hermes_paperclip_adapter_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nousresearch_hermes_paperclip_adapter_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nousresearch_hermes_paperclip_adapter_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_nousresearch_hermes_paperclip_adapter_available", "nousresearch_hermes_paperclip_adapter_get_info",
    "nousresearch_hermes_paperclip_adapter_memory_add", "nousresearch_hermes_paperclip_adapter_memory_search", "nousresearch_hermes_paperclip_adapter_run",
]
