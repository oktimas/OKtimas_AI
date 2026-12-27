"""Prism integration for OKTIMAS (1023/550) — api-spec.

Upstream : https://github.com/stoplightio/prism
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | mock_from_spec | mock_plan | spec_lint | codegen_plan | doc_site_plan

What OKTIMAS does with it: Mock server and proxy generated from an OpenAPI document (Prism).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1023, 'slug': 'stoplightio/prism', 'name': 'Prism', 'license': 'Apache-2.0', 'domain': 'api-spec', 'summary': 'Mock server and proxy generated from an OpenAPI document (Prism).', 'extra_ops': ['mock_from_spec', 'mock_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_stoplightio_prism_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def stoplightio_prism_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def stoplightio_prism_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def stoplightio_prism_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def stoplightio_prism_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_stoplightio_prism_available",
    "stoplightio_prism_get_info",
    "stoplightio_prism_memory_add",
    "stoplightio_prism_memory_search",
    "stoplightio_prism_run",
]
