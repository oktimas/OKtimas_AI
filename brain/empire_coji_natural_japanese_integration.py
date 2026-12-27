"""Natural Japanese integration for OKTIMAS (143 · coji/natural-japanese) — agent-skills.

Upstream : https://github.com/coji/natural-japanese
License  : MIT
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: Natural Japanese (coji) — agent-skill manifest checks, trigger planning and context budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'coji/natural-japanese', 'name': 'Natural Japanese', 'license': 'MIT', 'domain': 'agent-skills', 'summary': 'Natural Japanese (coji) — agent-skill manifest checks, trigger planning and context budget.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 143, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/coji/natural-japanese', 'stars': 2142, 'language': 'Python', 'size_kb': 8382, 'default_branch': 'main', 'pushed_at': '2026-11-06T12:31:51Z', 'archived': False, 'w2': True, 'num': 10479}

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


def is_coji_natural_japanese_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def coji_natural_japanese_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def coji_natural_japanese_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def coji_natural_japanese_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def coji_natural_japanese_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_coji_natural_japanese_available", "coji_natural_japanese_get_info",
    "coji_natural_japanese_memory_add", "coji_natural_japanese_memory_search", "coji_natural_japanese_run",
]
