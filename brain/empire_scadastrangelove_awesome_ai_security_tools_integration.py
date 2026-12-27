"""Awesome AI Security Tools integration for OKTIMAS (395 · scadastrangelove/awesome-ai-security-tools) — catalog-registry.

Upstream : https://github.com/scadastrangelove/awesome-ai-security-tools
License  : CC0-1.0
Tier     : native-offline
Ops      : demo | catalog_search | catalog_entry | catalog_audit

What OKTIMAS does with it: A curated list of public-source, research, and commercial tools for AI security and AI-assisted cybersecurity — autotriage, agent security, AI/ML supply chain, pentest agents, AI SAST,… — catalog search, entry lookup and corpus audit.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'scadastrangelove/awesome-ai-security-tools', 'name': 'Awesome AI Security Tools', 'license': 'CC0-1.0', 'domain': 'catalog-registry', 'summary': 'A curated list of public-source, research, and commercial tools for AI security and AI-assisted cybersecurity — autotriage, agent security, AI/ML supply chain, pentest agents, AI SAST,… — catalog search, entry lookup and corpus audit.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Creative Commons Zero 1.0', 'link_status': 'ok', 'user_num': 395, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/scadastrangelove/awesome-ai-security-tools', 'stars': 1829, 'language': 'Python', 'size_kb': 1696, 'default_branch': 'main', 'pushed_at': '2026-12-19T15:20:52Z', 'archived': False, 'w2': True, 'num': 10719}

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


def is_scadastrangelove_awesome_ai_security_tools_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def scadastrangelove_awesome_ai_security_tools_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def scadastrangelove_awesome_ai_security_tools_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def scadastrangelove_awesome_ai_security_tools_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def scadastrangelove_awesome_ai_security_tools_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_scadastrangelove_awesome_ai_security_tools_available", "scadastrangelove_awesome_ai_security_tools_get_info",
    "scadastrangelove_awesome_ai_security_tools_memory_add", "scadastrangelove_awesome_ai_security_tools_memory_search", "scadastrangelove_awesome_ai_security_tools_run",
]
