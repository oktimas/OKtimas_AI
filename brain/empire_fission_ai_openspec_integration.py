"""OpenSpec integration for OKTIMAS (1229/550) — agent-workflow.

Upstream : https://github.com/Fission-AI/OpenSpec
License  : MIT
Tier     : native-offline
Ops      : demo | spec_plan | iteration_plan | acceptance_check | agent_cost_plan

What OKTIMAS does with it: Spec-driven development workflow where change proposals are written and approved before code is generated.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1229, 'slug': 'Fission-AI/OpenSpec', 'name': 'OpenSpec', 'license': 'MIT', 'domain': 'agent-workflow', 'summary': 'Spec-driven development workflow where change proposals are written and approved before code is generated.', 'extra_ops': ['spec_plan', 'iteration_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_fission_ai_openspec_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def fission_ai_openspec_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def fission_ai_openspec_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def fission_ai_openspec_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def fission_ai_openspec_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_fission_ai_openspec_available",
    "fission_ai_openspec_get_info",
    "fission_ai_openspec_memory_add",
    "fission_ai_openspec_memory_search",
    "fission_ai_openspec_run",
]
