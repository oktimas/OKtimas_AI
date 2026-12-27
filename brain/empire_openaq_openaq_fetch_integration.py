"""openaq fetch integration for OKTIMAS (3246/550) — weather-climate.

Upstream : https://github.com/openaq/openaq-fetch
License  : MIT
Tier     : native-offline
Ops      : demo | grib_plan | station_qc | forecast_verify

What OKTIMAS does with it: OpenAQ fetcher that archives global air-quality measurements

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3246, 'slug': 'openaq/openaq-fetch', 'name': 'openaq fetch', 'license': 'MIT', 'domain': 'weather-climate', 'summary': 'OpenAQ fetcher that archives global air-quality measurements', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.md)'}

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


def is_openaq_openaq_fetch_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openaq_openaq_fetch_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openaq_openaq_fetch_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openaq_openaq_fetch_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openaq_openaq_fetch_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openaq_openaq_fetch_available",
    "openaq_openaq_fetch_get_info",
    "openaq_openaq_fetch_memory_add",
    "openaq_openaq_fetch_memory_search",
    "openaq_openaq_fetch_run",
]
