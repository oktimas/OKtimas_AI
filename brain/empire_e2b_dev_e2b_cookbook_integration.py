"""e2b-cookbook integration for OKTIMAS (8111/550) — agent-sdk.

Upstream : https://github.com/e2b-dev/e2b-cookbook
License  : unverified
Tier     : native-offline
Ops      : demo | agent_spec | tool_schema | handoff_plan | agent_cost_plan

What OKTIMAS does with it: e2b-cookbook (e2b-dev) — agent spec, tool schema and per-run cost budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8111, 'slug': 'e2b-dev/e2b-cookbook', 'name': 'e2b-cookbook', 'license': 'unverified', 'domain': 'agent-sdk', 'summary': 'e2b-cookbook (e2b-dev) — agent spec, tool schema and per-run cost budget.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_e2b_dev_e2b_cookbook_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def e2b_dev_e2b_cookbook_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def e2b_dev_e2b_cookbook_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def e2b_dev_e2b_cookbook_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def e2b_dev_e2b_cookbook_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_e2b_dev_e2b_cookbook_available",
    "e2b_dev_e2b_cookbook_get_info",
    "e2b_dev_e2b_cookbook_memory_add",
    "e2b_dev_e2b_cookbook_memory_search",
    "e2b_dev_e2b_cookbook_run",
]
