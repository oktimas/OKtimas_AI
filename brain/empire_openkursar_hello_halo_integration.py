"""Hello Halo integration for OKTIMAS (268 · openkursar/hello-halo) — desktop-app.

Upstream : https://github.com/openkursar/hello-halo
License  : MIT
Tier     : native-offline
Ops      : demo | desktop_plan | bundle_plan | sign_plan | runtime_budget

What OKTIMAS does with it: 7×24 Desktop AI Agent for Everyone. Visual AI assistant with remote access, file management, and built-in AI browser. — desktop plans, bundle plans and runtime budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'openkursar/hello-halo', 'name': 'Hello Halo', 'license': 'MIT', 'domain': 'desktop-app', 'summary': '7×24 Desktop AI Agent for Everyone. Visual AI assistant with remote access, file management, and built-in AI browser. — desktop plans, bundle plans and runtime budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 268, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/openkursar/hello-halo', 'stars': 1958, 'language': 'TypeScript', 'size_kb': 58245, 'default_branch': 'main', 'pushed_at': '2026-12-19T15:20:19Z', 'archived': False, 'w2': True, 'num': 10598}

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


def is_openkursar_hello_halo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openkursar_hello_halo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openkursar_hello_halo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openkursar_hello_halo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openkursar_hello_halo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_openkursar_hello_halo_available", "openkursar_hello_halo_get_info",
    "openkursar_hello_halo_memory_add", "openkursar_hello_halo_memory_search", "openkursar_hello_halo_run",
]
