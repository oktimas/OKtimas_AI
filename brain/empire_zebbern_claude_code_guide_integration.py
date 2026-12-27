"""Claude Code Guide integration for OKTIMAS (2772/550) — learning-corpus.

Upstream : https://github.com/zebbern/claude-code-guide
License  : MIT
Tier     : native-offline
Ops      : demo | study_plan | curriculum_map | corpus_audit | exercise_plan

What OKTIMAS does with it: Claude Code guide: setup, commands, workflows, agents and skills from beginner to power user.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2772, 'slug': 'zebbern/claude-code-guide', 'name': 'Claude Code Guide', 'license': 'MIT', 'domain': 'learning-corpus', 'summary': 'Claude Code guide: setup, commands, workflows, agents and skills from beginner to power user.', 'extra_ops': ['study_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_zebbern_claude_code_guide_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zebbern_claude_code_guide_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zebbern_claude_code_guide_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zebbern_claude_code_guide_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zebbern_claude_code_guide_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zebbern_claude_code_guide_available",
    "zebbern_claude_code_guide_get_info",
    "zebbern_claude_code_guide_memory_add",
    "zebbern_claude_code_guide_memory_search",
    "zebbern_claude_code_guide_run",
]
