"""Kiln integration for OKTIMAS (2682/550) — mlops-platform.

Upstream : https://github.com/Kiln-AI/Kiln
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | llm_eval_budget | serve_plan | rollout_check | serve_budget

What OKTIMAS does with it: Build, evaluate and optimise AI systems: evals, RAG, agents, fine-tuning and synthetic data.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2682, 'slug': 'Kiln-AI/Kiln', 'name': 'Kiln', 'license': 'NOASSERTION', 'domain': 'mlops-platform', 'summary': 'Build, evaluate and optimise AI systems: evals, RAG, agents, fine-tuning and synthetic data.', 'extra_ops': ['llm_eval_budget'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_kiln_ai_kiln_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kiln_ai_kiln_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kiln_ai_kiln_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kiln_ai_kiln_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kiln_ai_kiln_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_kiln_ai_kiln_available",
    "kiln_ai_kiln_get_info",
    "kiln_ai_kiln_memory_add",
    "kiln_ai_kiln_memory_search",
    "kiln_ai_kiln_run",
]
