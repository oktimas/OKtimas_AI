"""Academic Writing Skills integration for OKTIMAS (3721/550) — prompt-optimization.

Upstream : https://github.com/WenyuChiou/academic-writing-skills
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Evidence-locked academic writing & peer-review skills (EN/繁中/简中) — one-command .docx/.tex manuscript doctor & safe Word Track Changes write-back. Works in Claude Code, Codex, Cursor, OpenClaw, Meta Muse, Factory Droid & Web Chat.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3721, 'slug': 'WenyuChiou/academic-writing-skills', 'name': 'Academic Writing Skills', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Evidence-locked academic writing & peer-review skills (EN/繁中/简中) — one-command .docx/.tex manuscript doctor & safe Word Track Changes write-back. Works in Claude Code, Codex, Cursor, OpenClaw, Meta Muse, Factory Droid & Web Chat.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_wenyuchiou_academic_writing_skills_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def wenyuchiou_academic_writing_skills_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def wenyuchiou_academic_writing_skills_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def wenyuchiou_academic_writing_skills_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def wenyuchiou_academic_writing_skills_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_wenyuchiou_academic_writing_skills_available",
    "wenyuchiou_academic_writing_skills_get_info",
    "wenyuchiou_academic_writing_skills_memory_add",
    "wenyuchiou_academic_writing_skills_memory_search",
    "wenyuchiou_academic_writing_skills_run",
]
