"""AutoCodeRover integration for OKTIMAS (1216/550) — agent-harness.

Upstream : https://github.com/AutoCodeRoverSG/auto-code-rover
License  : unverified
Tier     : native-offline
Ops      : demo | repo_map | patch_plan | context_budget_plan | agent_cost_plan

What OKTIMAS does with it: Repository-level code agent that recovers issue context through AST search and patches with structured edits.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1216, 'slug': 'AutoCodeRoverSG/auto-code-rover', 'name': 'AutoCodeRover', 'license': 'unverified', 'domain': 'agent-harness', 'summary': 'Repository-level code agent that recovers issue context through AST search and patches with structured edits.', 'extra_ops': ['repo_map', 'patch_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_autocoderoversg_auto_code_rover_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def autocoderoversg_auto_code_rover_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def autocoderoversg_auto_code_rover_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def autocoderoversg_auto_code_rover_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def autocoderoversg_auto_code_rover_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_autocoderoversg_auto_code_rover_available",
    "autocoderoversg_auto_code_rover_get_info",
    "autocoderoversg_auto_code_rover_memory_add",
    "autocoderoversg_auto_code_rover_memory_search",
    "autocoderoversg_auto_code_rover_run",
]
