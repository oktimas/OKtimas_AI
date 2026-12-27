"""Claude Code Source Study integration for OKTIMAS (461 · luyao618/Claude-Code-Source-Study) — learning-corpus.

Upstream : https://github.com/luyao618/Claude-Code-Source-Study
License  : MIT
Tier     : native-offline
Ops      : demo | curriculum_map | study_plan | corpus_audit | exercise_plan

What OKTIMAS does with it: Deep dive into Claude Code's source code— learn from the best agent implementation out there. — curriculum maps, study plans and corpus audits.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'luyao618/Claude-Code-Source-Study', 'name': 'Claude Code Source Study', 'license': 'MIT', 'domain': 'learning-corpus', 'summary': "Deep dive into Claude Code's source code— learn from the best agent implementation out there. — curriculum maps, study plans and corpus audits.", 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 461, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/luyao618/Claude-Code-Source-Study', 'stars': 1750, 'language': 'TypeScript', 'size_kb': 1883, 'default_branch': 'main', 'pushed_at': '2026-06-03T08:06:23Z', 'archived': False, 'w2': True, 'num': 10782}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_luyao618_claude_code_source_study_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def luyao618_claude_code_source_study_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def luyao618_claude_code_source_study_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def luyao618_claude_code_source_study_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def luyao618_claude_code_source_study_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_luyao618_claude_code_source_study_available", "luyao618_claude_code_source_study_get_info",
    "luyao618_claude_code_source_study_memory_add", "luyao618_claude_code_source_study_memory_search", "luyao618_claude_code_source_study_run",
]
