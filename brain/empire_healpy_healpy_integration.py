"""healpy integration for OKTIMAS (1692/550) — astronomy.

Upstream : https://github.com/healpy/healpy
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | fov_plan | spectra_plan | obs_plan | photometry_plan

What OKTIMAS does with it: HEALPix spherical pixelisation for full-sky maps.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1692, 'slug': 'healpy/healpy', 'name': 'healpy', 'license': 'GPL-2.0', 'domain': 'astronomy', 'summary': 'HEALPix spherical pixelisation for full-sky maps.', 'extra_ops': ['fov_plan', 'spectra_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from COPYING)'}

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


def is_healpy_healpy_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def healpy_healpy_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def healpy_healpy_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def healpy_healpy_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def healpy_healpy_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_healpy_healpy_available",
    "healpy_healpy_get_info",
    "healpy_healpy_memory_add",
    "healpy_healpy_memory_search",
    "healpy_healpy_run",
]
