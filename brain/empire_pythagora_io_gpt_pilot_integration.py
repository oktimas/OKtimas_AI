"""gpt-pilot integration for OKTIMAS (7624/550) — agent-harness.

Upstream : https://github.com/Pythagora-io/gpt-pilot
License  : MIT
Tier     : native-offline
Ops      : demo | context_budget_plan | patch_plan | repo_map | agent_cost_plan

What OKTIMAS does with it: Gpt-pilot (Pythagora-io) — context-budget plans, patch plans, repo maps and agent cost plans.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7624, 'slug': 'Pythagora-io/gpt-pilot', 'name': 'gpt-pilot', 'license': 'MIT', 'domain': 'agent-harness', 'summary': 'Gpt-pilot (Pythagora-io) — context-budget plans, patch plans, repo maps and agent cost plans.', 'link_status': 'metadata-only', 'license_verified': True, 'license_detail': 'MIT (metadata from LICENSE)'}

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


def is_pythagora_io_gpt_pilot_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pythagora_io_gpt_pilot_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pythagora_io_gpt_pilot_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pythagora_io_gpt_pilot_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pythagora_io_gpt_pilot_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pythagora_io_gpt_pilot_available",
    "pythagora_io_gpt_pilot_get_info",
    "pythagora_io_gpt_pilot_memory_add",
    "pythagora_io_gpt_pilot_memory_search",
    "pythagora_io_gpt_pilot_run",
]
