"""Building A Coding Agent From Scratch Course integration for OKTIMAS (3495/550) — benchmark.

Upstream : https://github.com/itsdecodingai/building-a-coding-agent-from-scratch-course
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: Learn harness engineering by building Claude Code from scratch. Free, open-source course: 8 articles, 6 videos, 1 codebase.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3495, 'slug': 'itsdecodingai/building-a-coding-agent-from-scratch-course', 'name': 'Building A Coding Agent From Scratch Course', 'license': 'Apache-2.0', 'domain': 'benchmark', 'summary': 'Learn harness engineering by building Claude Code from scratch. Free, open-source course: 8 articles, 6 videos, 1 codebase.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_itsdecodingai_building_a_coding_agent_from_scratch_course_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def itsdecodingai_building_a_coding_agent_from_scratch_course_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def itsdecodingai_building_a_coding_agent_from_scratch_course_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def itsdecodingai_building_a_coding_agent_from_scratch_course_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def itsdecodingai_building_a_coding_agent_from_scratch_course_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_itsdecodingai_building_a_coding_agent_from_scratch_course_available",
    "itsdecodingai_building_a_coding_agent_from_scratch_course_get_info",
    "itsdecodingai_building_a_coding_agent_from_scratch_course_memory_add",
    "itsdecodingai_building_a_coding_agent_from_scratch_course_memory_search",
    "itsdecodingai_building_a_coding_agent_from_scratch_course_run",
]
