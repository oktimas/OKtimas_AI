"""Ginga integration for OKTIMAS (5197/550) — astronomy.

Upstream : https://github.com/ejeschke/ginga
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | obs_plan | fov_plan | photometry_plan | spectra_plan

What OKTIMAS does with it: Ginga (ejeschke) — observation planning (altitude/airmass), field-of-view, photometric SNR and spectral sampling.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5197, 'slug': 'ejeschke/ginga', 'name': 'Ginga', 'license': 'BSD-3-Clause', 'domain': 'astronomy', 'summary': 'Ginga (ejeschke) — observation planning (altitude/airmass), field-of-view, photometric SNR and spectral sampling.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE.txt)'}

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


def is_ejeschke_ginga_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ejeschke_ginga_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ejeschke_ginga_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ejeschke_ginga_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ejeschke_ginga_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ejeschke_ginga_available",
    "ejeschke_ginga_get_info",
    "ejeschke_ginga_memory_add",
    "ejeschke_ginga_memory_search",
    "ejeschke_ginga_run",
]
