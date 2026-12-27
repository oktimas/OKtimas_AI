"""cdx_toolkit integration for OKTIMAS (1793/550) — web-archive.

Upstream : https://github.com/cocrawler/cdx_toolkit
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | warc_plan | replay_plan | archive_plan | page_diff

What OKTIMAS does with it: Python access to the Wayback Machine CDX index.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1793, 'slug': 'cocrawler/cdx_toolkit', 'name': 'cdx_toolkit', 'license': 'Apache-2.0', 'domain': 'web-archive', 'summary': 'Python access to the Wayback Machine CDX index.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_cocrawler_cdx_toolkit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cocrawler_cdx_toolkit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cocrawler_cdx_toolkit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cocrawler_cdx_toolkit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cocrawler_cdx_toolkit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cocrawler_cdx_toolkit_available",
    "cocrawler_cdx_toolkit_get_info",
    "cocrawler_cdx_toolkit_memory_add",
    "cocrawler_cdx_toolkit_memory_search",
    "cocrawler_cdx_toolkit_run",
]
