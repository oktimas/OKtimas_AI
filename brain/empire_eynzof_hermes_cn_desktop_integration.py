"""Hermes CN Desktop integration for OKTIMAS (352 · Eynzof/Hermes-CN-Desktop) — desktop-app.

Upstream : https://github.com/Eynzof/Hermes-CN-Desktop
License  : NOASSERTION (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | desktop_plan | bundle_plan | sign_plan | runtime_budget

What OKTIMAS does with it: Hermes Agent CN desktop app, Windows-First, built with Tauri, Typescript and Rust. Isolated Hermes Agent core insides. — desktop plans, bundle plans and runtime budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'Eynzof/Hermes-CN-Desktop', 'name': 'Hermes CN Desktop', 'license': 'NOASSERTION', 'domain': 'desktop-app', 'summary': 'Hermes Agent CN desktop app, Windows-First, built with Tauri, Typescript and Rust. Isolated Hermes Agent core insides. — desktop plans, bundle plans and runtime budgets.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'Hermes Agent CN Desktop License Notice', 'link_status': 'ok', 'user_num': 352, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/Eynzof/Hermes-CN-Desktop', 'stars': 1843, 'language': 'TypeScript', 'size_kb': 65696, 'default_branch': 'main', 'pushed_at': '2026-12-20T13:10:14Z', 'archived': False, 'w2': True, 'num': 10677}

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


def is_eynzof_hermes_cn_desktop_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def eynzof_hermes_cn_desktop_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def eynzof_hermes_cn_desktop_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def eynzof_hermes_cn_desktop_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def eynzof_hermes_cn_desktop_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_eynzof_hermes_cn_desktop_available", "eynzof_hermes_cn_desktop_get_info",
    "eynzof_hermes_cn_desktop_memory_add", "eynzof_hermes_cn_desktop_memory_search", "eynzof_hermes_cn_desktop_run",
]
