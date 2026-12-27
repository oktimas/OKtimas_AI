"""AI Coding Starter Kit integration for OKTIMAS (7389/550) — prompt-optimization.

Upstream : https://github.com/CWS6206/ai-coding-starter-kit
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Kuratierte Agent Skills, Checklisten, Templates und Leitfäden für Schweizer Entwicklungsteams – direkt aus meinen Blog-Artikeln destilliert.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7389, 'slug': 'CWS6206/ai-coding-starter-kit', 'name': 'AI Coding Starter Kit', 'license': 'GPL-3.0', 'domain': 'prompt-optimization', 'summary': 'Kuratierte Agent Skills, Checklisten, Templates und Leitfäden für Schweizer Entwicklungsteams – direkt aus meinen Blog-Artikeln destilliert.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU General Public License v3.0'}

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


def is_cws6206_ai_coding_starter_kit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cws6206_ai_coding_starter_kit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cws6206_ai_coding_starter_kit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cws6206_ai_coding_starter_kit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cws6206_ai_coding_starter_kit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cws6206_ai_coding_starter_kit_available",
    "cws6206_ai_coding_starter_kit_get_info",
    "cws6206_ai_coding_starter_kit_memory_add",
    "cws6206_ai_coding_starter_kit_memory_search",
    "cws6206_ai_coding_starter_kit_run",
]
