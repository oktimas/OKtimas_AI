"""Kimi K2 5 integration for OKTIMAS (18 · MoonshotAI/Kimi-K2.5) — model-family.

Upstream : https://github.com/MoonshotAI/Kimi-K2.5
License  : MIT
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: Kimi K2 5 (MoonshotAI) — model cards, config review and quant plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'MoonshotAI/Kimi-K2.5', 'name': 'Kimi K2 5', 'license': 'MIT', 'domain': 'model-family', 'summary': 'Kimi K2 5 (MoonshotAI) — model cards, config review and quant plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 18, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/MoonshotAI/Kimi-K2.5', 'stars': 2322, 'language': '', 'size_kb': 6343, 'default_branch': 'master', 'pushed_at': '2026-08-06T10:42:43Z', 'archived': False, 'w2': True, 'num': 10368}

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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_moonshotai_kimi_k2_5_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def moonshotai_kimi_k2_5_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def moonshotai_kimi_k2_5_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def moonshotai_kimi_k2_5_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def moonshotai_kimi_k2_5_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_moonshotai_kimi_k2_5_available", "moonshotai_kimi_k2_5_get_info",
    "moonshotai_kimi_k2_5_memory_add", "moonshotai_kimi_k2_5_memory_search", "moonshotai_kimi_k2_5_run",
]
