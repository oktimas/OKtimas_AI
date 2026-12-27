"""RapiDoc integration for OKTIMAS (313 · rapi-doc/RapiDoc) — api-spec.

Upstream : https://github.com/rapi-doc/RapiDoc
License  : MIT
Tier     : native-offline
Ops      : demo | spec_lint | codegen_plan | doc_site_plan | mock_from_spec

What OKTIMAS does with it: RapiDoc: open-source tools for OpenAPI and Arazzo: the <rapi-doc> web component for interactive API references, a docs-as-code developer portal, a mock server, Arazzo workflows, PDFs and MCP — OpenAPI lint, codegen plans and mock plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'rapi-doc/RapiDoc', 'name': 'RapiDoc', 'license': 'MIT', 'domain': 'api-spec', 'summary': 'RapiDoc: open-source tools for OpenAPI and Arazzo: the <rapi-doc> web component for interactive API references, a docs-as-code developer portal, a mock server, Arazzo workflows, PDFs and MCP — OpenAPI lint, codegen plans and mock plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 313, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/rapi-doc/RapiDoc', 'stars': 1927, 'language': 'JavaScript', 'size_kb': 119129, 'default_branch': 'master', 'pushed_at': '2026-12-20T10:55:38Z', 'archived': False, 'w2': True, 'num': 10639}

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


def is_rapi_doc_rapidoc_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def rapi_doc_rapidoc_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def rapi_doc_rapidoc_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def rapi_doc_rapidoc_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def rapi_doc_rapidoc_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_rapi_doc_rapidoc_available", "rapi_doc_rapidoc_get_info",
    "rapi_doc_rapidoc_memory_add", "rapi_doc_rapidoc_memory_search", "rapi_doc_rapidoc_run",
]
