"""HarnessRouter integration for OKTIMAS (2788/550) — agent-harness.

Upstream : https://github.com/HarnessRouter/harnessrouter
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | agent_spec | context_budget_plan | patch_plan | repo_map | agent_cost_plan

What OKTIMAS does with it: Self-hosted unified interface for agent harnesses: run Codex, Claude Code, Hermes and others through one API.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2788, 'slug': 'HarnessRouter/harnessrouter', 'name': 'HarnessRouter', 'license': 'Apache-2.0', 'domain': 'agent-harness', 'summary': 'Self-hosted unified interface for agent harnesses: run Codex, Claude Code, Hermes and others through one API.', 'extra_ops': ['agent_spec'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_harnessrouter_harnessrouter_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def harnessrouter_harnessrouter_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def harnessrouter_harnessrouter_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def harnessrouter_harnessrouter_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def harnessrouter_harnessrouter_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_harnessrouter_harnessrouter_available",
    "harnessrouter_harnessrouter_get_info",
    "harnessrouter_harnessrouter_memory_add",
    "harnessrouter_harnessrouter_memory_search",
    "harnessrouter_harnessrouter_run",
]
