"""minbpe integration for OKTIMAS (2672/550) — learning-science.

Upstream : https://github.com/karpathy/minbpe
License  : MIT
Tier     : native-offline
Ops      : demo | srs_schedule | retention_estimate | assessment_plan | curriculum_plan

What OKTIMAS does with it: Minimal byte-pair-encoding tokenizer implementation with tests.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2672, 'slug': 'karpathy/minbpe', 'name': 'minbpe', 'license': 'MIT', 'domain': 'learning-science', 'summary': 'Minimal byte-pair-encoding tokenizer implementation with tests.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_karpathy_minbpe_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def karpathy_minbpe_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def karpathy_minbpe_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def karpathy_minbpe_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def karpathy_minbpe_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_karpathy_minbpe_available",
    "karpathy_minbpe_get_info",
    "karpathy_minbpe_memory_add",
    "karpathy_minbpe_memory_search",
    "karpathy_minbpe_run",
]
