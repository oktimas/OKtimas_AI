"""Awesome LLM Skills integration for OKTIMAS (314 · Prat011/awesome-llm-skills) — catalog-registry.

Upstream : https://github.com/Prat011/awesome-llm-skills
License  : unverified (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | catalog_search | catalog_entry | catalog_audit

What OKTIMAS does with it: A curated list of awesome LLM and AI Agent Skills, resources and tools for customising AI Agent workflows - that works with Claude Code, Codex, Gemini CLI and your custom AI Agents — catalog search, entry lookup and corpus audit.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'Prat011/awesome-llm-skills', 'name': 'Awesome LLM Skills', 'license': 'unverified', 'domain': 'catalog-registry', 'summary': 'A curated list of awesome LLM and AI Agent Skills, resources and tools for customising AI Agent workflows - that works with Claude Code, Codex, Gemini CLI and your custom AI Agents — catalog search, entry lookup and corpus audit.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'no licence metadata and no LICENSE file', 'link_status': 'unknown', 'user_num': 314, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/Prat011/awesome-llm-skills', 'stars': 1929, 'language': 'Python', 'size_kb': 3219, 'default_branch': 'master', 'pushed_at': '2026-07-14T09:53:56Z', 'archived': False, 'w2': True, 'num': 10640}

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


def is_prat011_awesome_llm_skills_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def prat011_awesome_llm_skills_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def prat011_awesome_llm_skills_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def prat011_awesome_llm_skills_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def prat011_awesome_llm_skills_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_prat011_awesome_llm_skills_available", "prat011_awesome_llm_skills_get_info",
    "prat011_awesome_llm_skills_memory_add", "prat011_awesome_llm_skills_memory_search", "prat011_awesome_llm_skills_run",
]
