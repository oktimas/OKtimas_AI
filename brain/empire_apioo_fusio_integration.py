"""Fusio integration for OKTIMAS (145 · apioo/fusio) — api-spec.

Upstream : https://github.com/apioo/fusio
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | spec_lint | codegen_plan | doc_site_plan | mock_from_spec

What OKTIMAS does with it: Self-Hosted API Management for Builders — OpenAPI lint, codegen plans and mock plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'apioo/fusio', 'name': 'Fusio', 'license': 'Apache-2.0', 'domain': 'api-spec', 'summary': 'Self-Hosted API Management for Builders — OpenAPI lint, codegen plans and mock plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 145, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/apioo/fusio', 'stars': 2134, 'language': 'PHP', 'size_kb': 31349, 'default_branch': 'master', 'pushed_at': '2026-12-17T19:37:46Z', 'archived': False, 'w2': True, 'num': 10480}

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


def is_apioo_fusio_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def apioo_fusio_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def apioo_fusio_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def apioo_fusio_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def apioo_fusio_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_apioo_fusio_available", "apioo_fusio_get_info",
    "apioo_fusio_memory_add", "apioo_fusio_memory_search", "apioo_fusio_run",
]
