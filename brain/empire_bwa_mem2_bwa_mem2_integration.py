"""BWA-MEM2 integration for OKTIMAS (5207/550) — bioinformatics.

Upstream : https://github.com/bwa-mem2/bwa-mem2
License  : MIT
Tier     : native-offline
Ops      : demo | seq_qc_plan | alignment_plan | variant_calling_plan | rna_quant_plan | pipeline_resources

What OKTIMAS does with it: BWA-MEM2 (bwa-mem2) — sequencing QC, alignment/variant/quantification plans and pipeline resource budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5207, 'slug': 'bwa-mem2/bwa-mem2', 'name': 'BWA-MEM2', 'license': 'MIT', 'domain': 'bioinformatics', 'summary': 'BWA-MEM2 (bwa-mem2) — sequencing QC, alignment/variant/quantification plans and pipeline resource budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_bwa_mem2_bwa_mem2_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def bwa_mem2_bwa_mem2_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def bwa_mem2_bwa_mem2_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def bwa_mem2_bwa_mem2_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def bwa_mem2_bwa_mem2_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_bwa_mem2_bwa_mem2_available",
    "bwa_mem2_bwa_mem2_get_info",
    "bwa_mem2_bwa_mem2_memory_add",
    "bwa_mem2_bwa_mem2_memory_search",
    "bwa_mem2_bwa_mem2_run",
]
