"""Beautify Github Readme integration for OKTIMAS (177 · oil-oil/beautify-github-readme) — agent-skills.

Upstream : https://github.com/oil-oil/beautify-github-readme
License  : MIT
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: README design skill for Claude Code & Codex. 帮你把 GitHub README 做得好看又好懂。 — agent-skill manifest checks, trigger planning and context budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'oil-oil/beautify-github-readme', 'name': 'Beautify Github Readme', 'license': 'MIT', 'domain': 'agent-skills', 'summary': 'README design skill for Claude Code & Codex. 帮你把 GitHub README 做得好看又好懂。 — agent-skill manifest checks, trigger planning and context budget.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 177, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/oil-oil/beautify-github-readme', 'stars': 2111, 'language': 'Python', 'size_kb': 9991, 'default_branch': 'main', 'pushed_at': '2026-12-17T14:49:57Z', 'archived': False, 'w2': True, 'num': 10510}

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


def is_oil_oil_beautify_github_readme_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def oil_oil_beautify_github_readme_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def oil_oil_beautify_github_readme_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def oil_oil_beautify_github_readme_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def oil_oil_beautify_github_readme_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_oil_oil_beautify_github_readme_available", "oil_oil_beautify_github_readme_get_info",
    "oil_oil_beautify_github_readme_memory_add", "oil_oil_beautify_github_readme_memory_search", "oil_oil_beautify_github_readme_run",
]
