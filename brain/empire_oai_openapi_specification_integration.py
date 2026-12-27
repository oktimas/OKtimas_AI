"""OpenAPI-Specification integration for OKTIMAS (6843/550) — api-spec.

Upstream : https://github.com/OAI/OpenAPI-Specification
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | spec_lint | codegen_plan | doc_site_plan | mock_from_spec

What OKTIMAS does with it: OpenAPI-Specification (OAI) — spec plan, lint/contract check and mock/example matrix.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6843, 'slug': 'OAI/OpenAPI-Specification', 'name': 'OpenAPI-Specification', 'license': 'Apache-2.0', 'domain': 'api-spec', 'summary': 'OpenAPI-Specification (OAI) — spec plan, lint/contract check and mock/example matrix.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_oai_openapi_specification_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def oai_openapi_specification_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def oai_openapi_specification_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def oai_openapi_specification_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def oai_openapi_specification_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_oai_openapi_specification_available",
    "oai_openapi_specification_get_info",
    "oai_openapi_specification_memory_add",
    "oai_openapi_specification_memory_search",
    "oai_openapi_specification_run",
]
