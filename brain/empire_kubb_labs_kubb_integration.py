"""Kubb integration for OKTIMAS (359 · kubb-labs/kubb) — api-codegen.

Upstream : https://github.com/kubb-labs/kubb
License  : MIT
Tier     : native-offline
Ops      : demo | spec_parse | codegen_plan_adv | breaking_change_check | spec_diff

What OKTIMAS does with it: Turn your API spec into type-safe code. Generate TypeScript types, API clients, hooks, validators and mocks from a spec such as OpenAPI. — spec parsing, codegen plans and breaking-change checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'kubb-labs/kubb', 'name': 'Kubb', 'license': 'MIT', 'domain': 'api-codegen', 'summary': 'Turn your API spec into type-safe code. Generate TypeScript types, API clients, hooks, validators and mocks from a spec such as OpenAPI. — spec parsing, codegen plans and breaking-change checks.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 359, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/kubb-labs/kubb', 'stars': 1882, 'language': 'TypeScript', 'size_kb': 148649, 'default_branch': 'main', 'pushed_at': '2026-12-20T10:48:03Z', 'archived': False, 'w2': True, 'num': 10684}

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


def is_kubb_labs_kubb_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kubb_labs_kubb_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kubb_labs_kubb_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kubb_labs_kubb_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kubb_labs_kubb_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_kubb_labs_kubb_available", "kubb_labs_kubb_get_info",
    "kubb_labs_kubb_memory_add", "kubb_labs_kubb_memory_search", "kubb_labs_kubb_run",
]
