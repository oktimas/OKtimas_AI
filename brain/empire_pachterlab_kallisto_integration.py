"""kallisto integration for OKTIMAS (1395/550) — bioinformatics.

Upstream : https://github.com/pachterlab/kallisto
License  : unverified
Tier     : native-offline
Ops      : demo | rna_quant_plan | seq_qc_plan | alignment_plan | variant_calling_plan | pipeline_resources

What OKTIMAS does with it: Fast pseudo-alignment for transcript abundance estimation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1395, 'slug': 'pachterlab/kallisto', 'name': 'kallisto', 'license': 'unverified', 'domain': 'bioinformatics', 'summary': 'Fast pseudo-alignment for transcript abundance estimation.', 'extra_ops': ['rna_quant_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_pachterlab_kallisto_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pachterlab_kallisto_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pachterlab_kallisto_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pachterlab_kallisto_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pachterlab_kallisto_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pachterlab_kallisto_available",
    "pachterlab_kallisto_get_info",
    "pachterlab_kallisto_memory_add",
    "pachterlab_kallisto_memory_search",
    "pachterlab_kallisto_run",
]
