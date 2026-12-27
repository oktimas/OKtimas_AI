"""The Odin Project integration for OKTIMAS (1384/550) — assessment-tool.

Upstream : https://github.com/TheOdinProject/curriculum
License  : unverified
Tier     : native-offline
Ops      : demo | rubric_plan | contest_policy | grader_plan | testcase_plan

What OKTIMAS does with it: Open curriculum for full-stack development with project checkpoints.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1384, 'slug': 'TheOdinProject/curriculum', 'name': 'The Odin Project', 'license': 'unverified', 'domain': 'assessment-tool', 'summary': 'Open curriculum for full-stack development with project checkpoints.', 'extra_ops': ['rubric_plan', 'contest_policy'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_theodinproject_curriculum_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def theodinproject_curriculum_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def theodinproject_curriculum_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def theodinproject_curriculum_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def theodinproject_curriculum_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_theodinproject_curriculum_available",
    "theodinproject_curriculum_get_info",
    "theodinproject_curriculum_memory_add",
    "theodinproject_curriculum_memory_search",
    "theodinproject_curriculum_run",
]
