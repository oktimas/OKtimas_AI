"""brms integration for OKTIMAS (2910/550) — sensitivity-uq.

Upstream : https://github.com/paul-buerkner/brms
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | sobol_index | sample_plan | surrogate_plan

What OKTIMAS does with it: brms Bayesian regression with Stan.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2910, 'slug': 'paul-buerkner/brms', 'name': 'brms', 'license': 'GPL-2.0', 'domain': 'sensitivity-uq', 'summary': 'brms Bayesian regression with Stan.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from LICENSE)'}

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


def is_paul_buerkner_brms_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def paul_buerkner_brms_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def paul_buerkner_brms_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def paul_buerkner_brms_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def paul_buerkner_brms_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_paul_buerkner_brms_available",
    "paul_buerkner_brms_get_info",
    "paul_buerkner_brms_memory_add",
    "paul_buerkner_brms_memory_search",
    "paul_buerkner_brms_run",
]
