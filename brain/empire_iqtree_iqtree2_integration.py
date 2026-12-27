"""IQ-TREE 2 integration for OKTIMAS (5224/550) — bioinformatics.

Upstream : https://github.com/iqtree/iqtree2
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | seq_qc_plan | alignment_plan | variant_calling_plan | rna_quant_plan | pipeline_resources

What OKTIMAS does with it: IQ-TREE 2 (iqtree) — sequencing QC, alignment/variant/quantification plans and pipeline resource budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5224, 'slug': 'iqtree/iqtree2', 'name': 'IQ-TREE 2', 'license': 'GPL-2.0', 'domain': 'bioinformatics', 'summary': 'IQ-TREE 2 (iqtree) — sequencing QC, alignment/variant/quantification plans and pipeline resource budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from LICENSE)'}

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


def is_iqtree_iqtree2_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def iqtree_iqtree2_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def iqtree_iqtree2_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def iqtree_iqtree2_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def iqtree_iqtree2_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_iqtree_iqtree2_available",
    "iqtree_iqtree2_get_info",
    "iqtree_iqtree2_memory_add",
    "iqtree_iqtree2_memory_search",
    "iqtree_iqtree2_run",
]
