"""htmldate integration for OKTIMAS (862/550) — web-extract.

Upstream : https://github.com/adbar/htmldate
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | page_metadata | extract_text | extract_links | html_clean

What OKTIMAS does with it: Publication date extraction for web pages.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 862, 'slug': 'adbar/htmldate', 'name': 'htmldate', 'license': 'Apache-2.0', 'domain': 'web-extract', 'summary': 'Publication date extraction for web pages.', 'extra_ops': ['page_metadata'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_adbar_htmldate_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def adbar_htmldate_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def adbar_htmldate_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def adbar_htmldate_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def adbar_htmldate_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_adbar_htmldate_available",
    "adbar_htmldate_get_info",
    "adbar_htmldate_memory_add",
    "adbar_htmldate_memory_search",
    "adbar_htmldate_run",
]
