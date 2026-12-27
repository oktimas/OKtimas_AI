"""Awesome Claude Video Skills integration for OKTIMAS (2964/550) — video.

Upstream : https://github.com/zhuyansen/awesome-claude-video-skills
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | study_plan | transcode_plan | scene_split | render_plan

What OKTIMAS does with it: Open-source skills and toolkits that let coding agents make video, with 180 repos grouped by type.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2964, 'slug': 'zhuyansen/awesome-claude-video-skills', 'name': 'Awesome Claude Video Skills', 'license': 'NOASSERTION', 'domain': 'video', 'summary': 'Open-source skills and toolkits that let coding agents make video, with 180 repos grouped by type.', 'extra_ops': ['study_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_zhuyansen_awesome_claude_video_skills_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zhuyansen_awesome_claude_video_skills_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zhuyansen_awesome_claude_video_skills_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zhuyansen_awesome_claude_video_skills_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zhuyansen_awesome_claude_video_skills_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zhuyansen_awesome_claude_video_skills_available",
    "zhuyansen_awesome_claude_video_skills_get_info",
    "zhuyansen_awesome_claude_video_skills_memory_add",
    "zhuyansen_awesome_claude_video_skills_memory_search",
    "zhuyansen_awesome_claude_video_skills_run",
]
