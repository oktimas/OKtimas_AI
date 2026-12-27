"""openvas scanner integration for OKTIMAS (3434/550) — general.

Upstream : https://github.com/greenbone/openvas-scanner
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | plan | score | compress

What OKTIMAS does with it: This repository contains the scanner component for Greenbone Community Edition.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3434, 'slug': 'greenbone/openvas-scanner', 'name': 'openvas scanner', 'license': 'GPL-2.0', 'domain': 'general', 'summary': 'This repository contains the scanner component for Greenbone Community Edition.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from COPYING)'}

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


def is_greenbone_openvas_scanner_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def greenbone_openvas_scanner_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def greenbone_openvas_scanner_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def greenbone_openvas_scanner_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def greenbone_openvas_scanner_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_greenbone_openvas_scanner_available",
    "greenbone_openvas_scanner_get_info",
    "greenbone_openvas_scanner_memory_add",
    "greenbone_openvas_scanner_memory_search",
    "greenbone_openvas_scanner_run",
]
