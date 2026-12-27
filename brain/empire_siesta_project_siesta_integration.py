"""siesta integration for OKTIMAS (3783/550) — quantum-chemistry.

Upstream : https://github.com/siesta-project/siesta
License  : unverified
Tier     : native-offline
Ops      : demo | qchem_plan | basis_check | scf_budget

What OKTIMAS does with it: Siesta (siesta-project) — run plans, basis-set checks and SCF cost budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3783, 'slug': 'siesta-project/siesta', 'name': 'siesta', 'license': 'unverified', 'domain': 'quantum-chemistry', 'summary': 'Siesta (siesta-project) — run plans, basis-set checks and SCF cost budgets.', 'link_status': 'missing', 'canonical_url': 'https://gitlab.com/siesta-project/siesta', 'license_verified': False, 'license_detail': 'unavailable: GitHub API 404 — repo missing or renamed'}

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
"canonical_url": SPEC["canonical_url"],}


def is_siesta_project_siesta_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def siesta_project_siesta_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def siesta_project_siesta_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def siesta_project_siesta_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def siesta_project_siesta_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_siesta_project_siesta_available",
    "siesta_project_siesta_get_info",
    "siesta_project_siesta_memory_add",
    "siesta_project_siesta_memory_search",
    "siesta_project_siesta_run",
]
