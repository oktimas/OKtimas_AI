"""Openguardrails integration for OKTIMAS (11131/550) — post-training-rl.

Upstream : https://github.com/openguardrails/openguardrails
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | config_review | train_plan | loss | dataset_audit | grpo

What OKTIMAS does with it: Open-source guardrails that keep humans in control of AI agents. Write a policy once. Enforce it across your agents, tools, and workflows. Manage AI gateway, guardrails, tool permissions, sandboxes, and endpoint agents in one console.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 11131, 'slug': 'openguardrails/openguardrails', 'name': 'Openguardrails', 'license': 'Apache-2.0', 'domain': 'post-training-rl', 'summary': 'Open-source guardrails that keep humans in control of AI agents. Write a policy once. Enforce it across your agents, tools, and workflows. Manage AI gateway, guardrails, tool permissions, sandboxes, and endpoint agents in one console.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_openguardrails_openguardrails_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openguardrails_openguardrails_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openguardrails_openguardrails_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openguardrails_openguardrails_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openguardrails_openguardrails_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openguardrails_openguardrails_available",
    "openguardrails_openguardrails_get_info",
    "openguardrails_openguardrails_memory_add",
    "openguardrails_openguardrails_memory_search",
    "openguardrails_openguardrails_run",
]
