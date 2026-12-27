"""Avogadro integration for OKTIMAS (5239/550) — cheminformatics.

Upstream : https://github.com/OpenChemistry/avogadrolibs
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | mol_check | smiles_stats | conformer_plan | descriptor_plan

What OKTIMAS does with it: Avogadro (OpenChemistry) — molecule checks (rule-of-five), SMILES statistics, conformer and descriptor compute plans.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5239, 'slug': 'OpenChemistry/avogadrolibs', 'name': 'Avogadro', 'license': 'BSD-3-Clause', 'domain': 'cheminformatics', 'summary': 'Avogadro (OpenChemistry) — molecule checks (rule-of-five), SMILES statistics, conformer and descriptor compute plans.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_openchemistry_avogadrolibs_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openchemistry_avogadrolibs_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openchemistry_avogadrolibs_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openchemistry_avogadrolibs_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openchemistry_avogadrolibs_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openchemistry_avogadrolibs_available",
    "openchemistry_avogadrolibs_get_info",
    "openchemistry_avogadrolibs_memory_add",
    "openchemistry_avogadrolibs_memory_search",
    "openchemistry_avogadrolibs_run",
]
