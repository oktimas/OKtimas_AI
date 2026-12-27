"""Salmon integration for OKTIMAS (1394/550) — bioinformatics.

Upstream : https://github.com/COMBINE-lab/salmon
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | rna_quant_plan | seq_qc_plan | alignment_plan | variant_calling_plan | pipeline_resources

What OKTIMAS does with it: Transcript quantification from RNA-seq without full alignment.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1394, 'slug': 'COMBINE-lab/salmon', 'name': 'Salmon', 'license': 'BSD-3-Clause', 'domain': 'bioinformatics', 'summary': 'Transcript quantification from RNA-seq without full alignment.', 'extra_ops': ['rna_quant_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_combine_lab_salmon_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def combine_lab_salmon_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def combine_lab_salmon_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def combine_lab_salmon_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def combine_lab_salmon_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_combine_lab_salmon_available",
    "combine_lab_salmon_get_info",
    "combine_lab_salmon_memory_add",
    "combine_lab_salmon_memory_search",
    "combine_lab_salmon_run",
]
