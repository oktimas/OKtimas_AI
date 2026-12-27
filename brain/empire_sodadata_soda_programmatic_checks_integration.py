"""soda-programmatic-checks integration for OKTIMAS (8131/550) — mlops-platform.

Upstream : https://github.com/sodadata/soda-programmatic-checks
License  : unverified
Tier     : native-offline
Ops      : demo | serve_plan | rollout_check | serve_budget

What OKTIMAS does with it: soda-programmatic-checks (sodadata) — pipeline plan, run check and compute budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8131, 'slug': 'sodadata/soda-programmatic-checks', 'name': 'soda-programmatic-checks', 'license': 'unverified', 'domain': 'mlops-platform', 'summary': 'soda-programmatic-checks (sodadata) — pipeline plan, run check and compute budget.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_sodadata_soda_programmatic_checks_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sodadata_soda_programmatic_checks_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sodadata_soda_programmatic_checks_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sodadata_soda_programmatic_checks_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sodadata_soda_programmatic_checks_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sodadata_soda_programmatic_checks_available",
    "sodadata_soda_programmatic_checks_get_info",
    "sodadata_soda_programmatic_checks_memory_add",
    "sodadata_soda_programmatic_checks_memory_search",
    "sodadata_soda_programmatic_checks_run",
]
