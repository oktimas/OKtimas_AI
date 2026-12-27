"""Good Story integration for OKTIMAS (6801/550) — prompt-optimization.

Upstream : https://github.com/Rimagination/good-story
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 科研论文写作 Skill，梳理论文主线和图表顺序，核对结论与证据。Scientific writing agent skill for structuring a paper, ordering figures and checking claims against evidence.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6801, 'slug': 'Rimagination/good-story', 'name': 'Good Story', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '科研论文写作 Skill，梳理论文主线和图表顺序，核对结论与证据。Scientific writing agent skill for structuring a paper, ordering figures and checking claims against evidence.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_rimagination_good_story_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def rimagination_good_story_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def rimagination_good_story_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def rimagination_good_story_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def rimagination_good_story_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_rimagination_good_story_available",
    "rimagination_good_story_get_info",
    "rimagination_good_story_memory_add",
    "rimagination_good_story_memory_search",
    "rimagination_good_story_run",
]
