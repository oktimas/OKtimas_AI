"""Galaxy integration for OKTIMAS (1403/550) — bioinformatics.

Upstream : https://github.com/galaxyproject/galaxy
License  : MIT
Tier     : native-offline
Ops      : demo | pipeline_resources | seq_qc_plan | alignment_plan | variant_calling_plan | rna_quant_plan

What OKTIMAS does with it: Web platform for running bioinformatics tools without code.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1403, 'slug': 'galaxyproject/galaxy', 'name': 'Galaxy', 'license': 'MIT', 'domain': 'bioinformatics', 'summary': 'Web platform for running bioinformatics tools without code.', 'extra_ops': ['pipeline_resources', 'seq_qc_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.txt)'}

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


def is_galaxyproject_galaxy_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def galaxyproject_galaxy_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def galaxyproject_galaxy_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def galaxyproject_galaxy_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def galaxyproject_galaxy_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_galaxyproject_galaxy_available",
    "galaxyproject_galaxy_get_info",
    "galaxyproject_galaxy_memory_add",
    "galaxyproject_galaxy_memory_search",
    "galaxyproject_galaxy_run",
]
