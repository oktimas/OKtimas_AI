"""tyk integration for OKTIMAS (3365/550) — network-ops.

Upstream : https://github.com/TykTechnologies/tyk
License  : MPL-2.0
Tier     : native-offline
Ops      : demo | capture_plan | throughput_plan | path_analysis

What OKTIMAS does with it: Open Source API and AI Gateway supporting REST, GraphQL, TCP, gRPC and MCP (Model Context Protocol)

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3365, 'slug': 'TykTechnologies/tyk', 'name': 'tyk', 'license': 'MPL-2.0', 'domain': 'network-ops', 'summary': 'Open Source API and AI Gateway supporting REST, GraphQL, TCP, gRPC and MCP (Model Context Protocol)', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MPL-2.0 (read from LICENSE.md)'}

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


def is_tyktechnologies_tyk_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tyktechnologies_tyk_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tyktechnologies_tyk_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tyktechnologies_tyk_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tyktechnologies_tyk_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tyktechnologies_tyk_available",
    "tyktechnologies_tyk_get_info",
    "tyktechnologies_tyk_memory_add",
    "tyktechnologies_tyk_memory_search",
    "tyktechnologies_tyk_run",
]
