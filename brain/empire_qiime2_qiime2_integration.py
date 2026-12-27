"""QIIME 2 integration for OKTIMAS (5200/550) — bioinformatics.

Upstream : https://github.com/qiime2/qiime2
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | seq_qc_plan | alignment_plan | variant_calling_plan | rna_quant_plan | pipeline_resources

What OKTIMAS does with it: QIIME 2 (qiime2) — sequencing QC, alignment/variant/quantification plans and pipeline resource budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5200, 'slug': 'qiime2/qiime2', 'name': 'QIIME 2', 'license': 'BSD-3-Clause', 'domain': 'bioinformatics', 'summary': 'QIIME 2 (qiime2) — sequencing QC, alignment/variant/quantification plans and pipeline resource budgets.', 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_qiime2_qiime2_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def qiime2_qiime2_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def qiime2_qiime2_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def qiime2_qiime2_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def qiime2_qiime2_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_qiime2_qiime2_available",
    "qiime2_qiime2_get_info",
    "qiime2_qiime2_memory_add",
    "qiime2_qiime2_memory_search",
    "qiime2_qiime2_run",
]
