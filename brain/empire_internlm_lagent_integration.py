"""Lagent integration for OKTIMAS (1211/550) — multi-agent.

Upstream : https://github.com/InternLM/lagent
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | agent_spec | handoff_plan | role_plan | debate_round | consensus_check | turn_budget

What OKTIMAS does with it: Lightweight framework for building LLM agents with tool and action abstractions over PyTorch.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1211, 'slug': 'InternLM/lagent', 'name': 'Lagent', 'license': 'Apache-2.0', 'domain': 'multi-agent', 'summary': 'Lightweight framework for building LLM agents with tool and action abstractions over PyTorch.', 'extra_ops': ['agent_spec', 'handoff_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_internlm_lagent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def internlm_lagent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def internlm_lagent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def internlm_lagent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def internlm_lagent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_internlm_lagent_available",
    "internlm_lagent_get_info",
    "internlm_lagent_memory_add",
    "internlm_lagent_memory_search",
    "internlm_lagent_run",
]
