"""XianYuApis integration for OKTIMAS (375 · cv-cat/XianYuApis) — e-commerce.

Upstream : https://github.com/cv-cat/XianYuApis
License  : unverified (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | store_plan | store_catalog_check | store_budget

What OKTIMAS does with it: XianYuApis (cv-cat) — storefront plans, catalog checks and order budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'cv-cat/XianYuApis', 'name': 'XianYuApis', 'license': 'unverified', 'domain': 'e-commerce', 'summary': 'XianYuApis (cv-cat) — storefront plans, catalog checks and order budgets.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'no licence metadata and no LICENSE file', 'link_status': 'unknown', 'user_num': 375, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/cv-cat/XianYuApis', 'stars': 1860, 'language': 'JavaScript', 'size_kb': 874, 'default_branch': 'master', 'pushed_at': '2026-08-18T15:05:23Z', 'archived': False, 'w2': True, 'num': 10699}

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


def is_cv_cat_xianyuapis_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cv_cat_xianyuapis_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cv_cat_xianyuapis_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cv_cat_xianyuapis_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cv_cat_xianyuapis_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_cv_cat_xianyuapis_available", "cv_cat_xianyuapis_get_info",
    "cv_cat_xianyuapis_memory_add", "cv_cat_xianyuapis_memory_search", "cv_cat_xianyuapis_run",
]
