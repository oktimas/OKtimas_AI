"""IELTS-practice integration for OKTIMAS (377/463) — learning-corpus.

Upstream : https://github.com/sallowayma-git/IELTS-practice
License  : GPL-3.0 (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | curriculum_map | study_plan | corpus_audit | exercise_plan

What OKTIMAS does with it: IELTS-practice (sallowayma-git) — index plan, link/licence check and topic-coverage matrix.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10132, 'slug': 'sallowayma-git/IELTS-practice', 'name': 'IELTS-practice', 'license': 'GPL-3.0', 'domain': 'learning-corpus', 'summary': 'IELTS-practice (sallowayma-git) — index plan, link/licence check and topic-coverage matrix.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 377, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/sallowayma-git/IELTS-practice'}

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
    "license_source": SPEC.get("license_source", "none"),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_sallowayma_git_ielts_practice_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sallowayma_git_ielts_practice_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sallowayma_git_ielts_practice_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sallowayma_git_ielts_practice_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sallowayma_git_ielts_practice_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sallowayma_git_ielts_practice_available",
    "sallowayma_git_ielts_practice_get_info",
    "sallowayma_git_ielts_practice_memory_add",
    "sallowayma_git_ielts_practice_memory_search",
    "sallowayma_git_ielts_practice_run",
]
