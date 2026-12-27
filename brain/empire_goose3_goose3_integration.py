"""goose3 integration for OKTIMAS (860/550) — web-extract.

Upstream : https://github.com/goose3/goose3
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | extract_text | page_metadata | extract_links | html_clean

What OKTIMAS does with it: Article extraction with metadata, images and authors (goose3).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 860, 'slug': 'goose3/goose3', 'name': 'goose3', 'license': 'Apache-2.0', 'domain': 'web-extract', 'summary': 'Article extraction with metadata, images and authors (goose3).', 'extra_ops': ['extract_text', 'page_metadata'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE.txt)'}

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


def is_goose3_goose3_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def goose3_goose3_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def goose3_goose3_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def goose3_goose3_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def goose3_goose3_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_goose3_goose3_available",
    "goose3_goose3_get_info",
    "goose3_goose3_memory_add",
    "goose3_goose3_memory_search",
    "goose3_goose3_run",
]
