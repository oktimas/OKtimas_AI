"""MiniMax-M2 integration for OKTIMAS (368/463) — model-family.

Upstream : https://github.com/MiniMax-AI/MiniMax-M2
License  : NOASSERTION (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: MiniMax-M2 (MiniMax-AI) — model plan, config/capability check and serving budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10124, 'slug': 'MiniMax-AI/MiniMax-M2', 'name': 'MiniMax-M2', 'license': 'NOASSERTION', 'domain': 'model-family', 'summary': 'MiniMax-M2 (MiniMax-AI) — model plan, config/capability check and serving budget.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 368, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/MiniMax-AI/MiniMax-M2'}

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
    "license_source": SPEC.get("license_source", "none"),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_minimax_ai_minimax_m2_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def minimax_ai_minimax_m2_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def minimax_ai_minimax_m2_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def minimax_ai_minimax_m2_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def minimax_ai_minimax_m2_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_minimax_ai_minimax_m2_available",
    "minimax_ai_minimax_m2_get_info",
    "minimax_ai_minimax_m2_memory_add",
    "minimax_ai_minimax_m2_memory_search",
    "minimax_ai_minimax_m2_run",
]
