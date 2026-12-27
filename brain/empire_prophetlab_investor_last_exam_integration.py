"""Investor Last Exam integration for OKTIMAS (6487/550) — agent-architecture.

Upstream : https://github.com/Prophetlab/Investor-Last-Exam
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Investor’s Last Exam: Can AI Agents Do Equity Investment Without Seeing the Future?.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6487, 'slug': 'Prophetlab/Investor-Last-Exam', 'name': 'Investor Last Exam', 'license': 'NOASSERTION', 'domain': 'agent-architecture', 'summary': 'Investor’s Last Exam: Can AI Agents Do Equity Investment Without Seeing the Future?.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_prophetlab_investor_last_exam_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def prophetlab_investor_last_exam_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def prophetlab_investor_last_exam_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def prophetlab_investor_last_exam_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def prophetlab_investor_last_exam_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_prophetlab_investor_last_exam_available",
    "prophetlab_investor_last_exam_get_info",
    "prophetlab_investor_last_exam_memory_add",
    "prophetlab_investor_last_exam_memory_search",
    "prophetlab_investor_last_exam_run",
]
