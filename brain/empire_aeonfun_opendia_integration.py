"""Opendia integration for OKTIMAS (279 · aeonfun/opendia) — browser-automation.

Upstream : https://github.com/aeonfun/opendia
License  : MIT
Tier     : native-offline
Ops      : demo | automation_plan | stealth_check | session_budget | browser_plan | selector_check | browser_budget

What OKTIMAS does with it: Connect your browser to AI models. Just use Dia on Chrome, Arc or Firefox. — browser run plans, selector checks and session budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'aeonfun/opendia', 'name': 'Opendia', 'license': 'MIT', 'domain': 'browser-automation', 'summary': 'Connect your browser to AI models. Just use Dia on Chrome, Arc or Firefox. — browser run plans, selector checks and session budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 279, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/aeonfun/opendia', 'stars': 1952, 'language': 'JavaScript', 'size_kb': 6951, 'default_branch': 'main', 'pushed_at': '2026-12-15T16:31:05Z', 'archived': False, 'w2': True, 'num': 10607}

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


def is_aeonfun_opendia_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aeonfun_opendia_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aeonfun_opendia_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aeonfun_opendia_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aeonfun_opendia_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_aeonfun_opendia_available", "aeonfun_opendia_get_info",
    "aeonfun_opendia_memory_add", "aeonfun_opendia_memory_search", "aeonfun_opendia_run",
]
