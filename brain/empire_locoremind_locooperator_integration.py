"""LocoOperator integration for OKTIMAS (6862/550) — model-family.

Upstream : https://github.com/LocoreMind/LocoOperator
License  : MIT
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: Local 4B codebase explorer agent distilled from Qwen3-Coder-Next.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6862, 'slug': 'LocoreMind/LocoOperator', 'name': 'LocoOperator', 'license': 'MIT', 'domain': 'model-family', 'summary': 'Local 4B codebase explorer agent distilled from Qwen3-Coder-Next.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_locoremind_locooperator_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def locoremind_locooperator_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def locoremind_locooperator_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def locoremind_locooperator_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def locoremind_locooperator_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_locoremind_locooperator_available",
    "locoremind_locooperator_get_info",
    "locoremind_locooperator_memory_add",
    "locoremind_locooperator_memory_search",
    "locoremind_locooperator_run",
]
