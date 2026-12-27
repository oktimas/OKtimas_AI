"""retrofit integration for OKTIMAS (803/5344) — mobile-framework.

Upstream : https://github.com/square/retrofit
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | mobileapp_plan | platform_check | mobileapp_budget

What OKTIMAS does with it: retrofit (square) — app architecture plans, platform-config checks and build budgets.

House implementation only.  The op algorithms are written from the upstream
README / paper / public API contract in the shared impl modules; no upstream
source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'square/retrofit', 'name': 'retrofit', 'license': 'Apache-2.0', 'domain': 'mobile-framework', 'summary': 'retrofit (square) — app architecture plans, platform-config checks and build budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 803, 'list_id': '905', 'source': 'user list 905 (2026-12-10)', 'num': 3561, 'url': 'https://github.com/square/retrofit'}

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
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_square_retrofit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def square_retrofit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def square_retrofit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def square_retrofit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def square_retrofit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_square_retrofit_available",
    "square_retrofit_get_info",
    "square_retrofit_memory_add",
    "square_retrofit_memory_search",
    "square_retrofit_run",
]
