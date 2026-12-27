"""react integration for OKTIMAS (760/5344) — frontend-framework.

Upstream : https://github.com/facebook/react
License  : MIT
Tier     : native-offline
Ops      : demo | frontend_plan | fe_route_check | frontend_budget

What OKTIMAS does with it: react (facebook) — app structure plans, route/state checks and bundle budgets.

House implementation only.  The op algorithms are written from the upstream
README / paper / public API contract in the shared impl modules; no upstream
source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'facebook/react', 'name': 'react', 'license': 'MIT', 'domain': 'frontend-framework', 'summary': 'react (facebook) — app structure plans, route/state checks and bundle budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 760, 'list_id': '905', 'source': 'user list 905 (2026-12-10)', 'num': 3546, 'url': 'https://github.com/facebook/react'}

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


def is_facebook_react_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def facebook_react_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def facebook_react_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def facebook_react_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def facebook_react_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_facebook_react_available",
    "facebook_react_get_info",
    "facebook_react_memory_add",
    "facebook_react_memory_search",
    "facebook_react_run",
]
