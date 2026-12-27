"""API Anything integration for OKTIMAS (2823/550) — web-extract.

Upstream : https://github.com/goodnight000/api-anything
License  : MIT
Tier     : native-offline
Ops      : demo | action_plan | extract_text | extract_links | page_metadata | html_clean

What OKTIMAS does with it: Turn any website into an API your agent can call, with self-healing when the site changes.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2823, 'slug': 'goodnight000/api-anything', 'name': 'API Anything', 'license': 'MIT', 'domain': 'web-extract', 'summary': 'Turn any website into an API your agent can call, with self-healing when the site changes.', 'extra_ops': ['action_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_goodnight000_api_anything_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def goodnight000_api_anything_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def goodnight000_api_anything_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def goodnight000_api_anything_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def goodnight000_api_anything_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_goodnight000_api_anything_available",
    "goodnight000_api_anything_get_info",
    "goodnight000_api_anything_memory_add",
    "goodnight000_api_anything_memory_search",
    "goodnight000_api_anything_run",
]
