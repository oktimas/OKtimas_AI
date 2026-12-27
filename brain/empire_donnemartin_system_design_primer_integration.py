"""system design primer integration for OKTIMAS (2637/550) — learning-science.

Upstream : https://github.com/donnemartin/system-design-primer
License  : CC-BY-4.0
Tier     : native-offline
Ops      : demo | srs_schedule | retention_estimate | assessment_plan | curriculum_plan

What OKTIMAS does with it: System-design interview primer: scalability patterns, real architectures and flashcards.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2637, 'slug': 'donnemartin/system-design-primer', 'name': 'system design primer', 'license': 'CC-BY-4.0', 'domain': 'learning-science', 'summary': 'System-design interview primer: scalability patterns, real architectures and flashcards.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'CC-BY-4.0 (read from LICENSE.txt)'}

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


def is_donnemartin_system_design_primer_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def donnemartin_system_design_primer_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def donnemartin_system_design_primer_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def donnemartin_system_design_primer_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def donnemartin_system_design_primer_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_donnemartin_system_design_primer_available",
    "donnemartin_system_design_primer_get_info",
    "donnemartin_system_design_primer_memory_add",
    "donnemartin_system_design_primer_memory_search",
    "donnemartin_system_design_primer_run",
]
