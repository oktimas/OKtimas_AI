"""Embodied First Exam integration for OKTIMAS (11175/550) — benchmark.

Upstream : https://github.com/mll-lab-nu/embodied-first-exam
License  : MIT
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: An agentic robotics benchmark for coding agents: 1,156 robot tasks in 35 suites on 47 robots, each answered with a program and verified in a separate sandbox. Runs on Harbor.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 11175, 'slug': 'mll-lab-nu/embodied-first-exam', 'name': 'Embodied First Exam', 'license': 'MIT', 'domain': 'benchmark', 'summary': 'An agentic robotics benchmark for coding agents: 1,156 robot tasks in 35 suites on 47 robots, each answered with a program and verified in a separate sandbox. Runs on Harbor.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_mll_lab_nu_embodied_first_exam_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mll_lab_nu_embodied_first_exam_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mll_lab_nu_embodied_first_exam_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mll_lab_nu_embodied_first_exam_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mll_lab_nu_embodied_first_exam_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mll_lab_nu_embodied_first_exam_available",
    "mll_lab_nu_embodied_first_exam_get_info",
    "mll_lab_nu_embodied_first_exam_memory_add",
    "mll_lab_nu_embodied_first_exam_memory_search",
    "mll_lab_nu_embodied_first_exam_run",
]
