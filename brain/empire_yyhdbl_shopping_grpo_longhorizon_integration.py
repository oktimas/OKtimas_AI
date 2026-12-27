"""Shopping Grpo Longhorizon integration for OKTIMAS (3944/550) — post-training-rl.

Upstream : https://github.com/YYHDBL/shopping-grpo-longhorizon
License  : unverified
Tier     : native-offline
Ops      : demo | config_review | train_plan | loss | dataset_audit | grpo

What OKTIMAS does with it: 面向长程购物 Agent 的可复现后训练.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3944, 'slug': 'YYHDBL/shopping-grpo-longhorizon', 'name': 'Shopping Grpo Longhorizon', 'license': 'unverified', 'domain': 'post-training-rl', 'summary': '面向长程购物 Agent 的可复现后训练.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_yyhdbl_shopping_grpo_longhorizon_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yyhdbl_shopping_grpo_longhorizon_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yyhdbl_shopping_grpo_longhorizon_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yyhdbl_shopping_grpo_longhorizon_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yyhdbl_shopping_grpo_longhorizon_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yyhdbl_shopping_grpo_longhorizon_available",
    "yyhdbl_shopping_grpo_longhorizon_get_info",
    "yyhdbl_shopping_grpo_longhorizon_memory_add",
    "yyhdbl_shopping_grpo_longhorizon_memory_search",
    "yyhdbl_shopping_grpo_longhorizon_run",
]
