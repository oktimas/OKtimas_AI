"""N8n AI Automations integration for OKTIMAS (491 · lucaswalter/n8n-ai-automations) — workflow-orchestration.

Upstream : https://github.com/lucaswalter/n8n-ai-automations
License  : unverified (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | durable_exec_plan | saga_plan | signal_wait_plan | orchestration_check

What OKTIMAS does with it: Collection of n8n workflows, n8n templates, AI automations, and AI agents created for The Recap AI YouTube channel and the AI Automation Mastery free Skool community. — durable execution plans, saga and signal checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'lucaswalter/n8n-ai-automations', 'name': 'N8n AI Automations', 'license': 'unverified', 'domain': 'workflow-orchestration', 'summary': 'Collection of n8n workflows, n8n templates, AI automations, and AI agents created for The Recap AI YouTube channel and the AI Automation Mastery free Skool community. — durable execution plans, saga and signal checks.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'no licence metadata and no LICENSE file', 'link_status': 'unknown', 'user_num': 491, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/lucaswalter/n8n-ai-automations', 'stars': 1724, 'language': '', 'size_kb': 366, 'default_branch': 'main', 'pushed_at': '2026-03-02T20:09:37Z', 'archived': False, 'w2': True, 'num': 10812}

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


def is_lucaswalter_n8n_ai_automations_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lucaswalter_n8n_ai_automations_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lucaswalter_n8n_ai_automations_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lucaswalter_n8n_ai_automations_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lucaswalter_n8n_ai_automations_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_lucaswalter_n8n_ai_automations_available", "lucaswalter_n8n_ai_automations_get_info",
    "lucaswalter_n8n_ai_automations_memory_add", "lucaswalter_n8n_ai_automations_memory_search", "lucaswalter_n8n_ai_automations_run",
]
