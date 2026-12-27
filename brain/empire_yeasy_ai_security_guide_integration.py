"""AI Security Guide integration for OKTIMAS (6371/550) — agent-architecture.

Upstream : https://github.com/yeasy/ai_security_guide
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 从原理到实践，全面掌握大语言模型与智能体的安全攻防之道 | Master the principles and practices of LLM and AI agent security, from attacks to defenses.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6371, 'slug': 'yeasy/ai_security_guide', 'name': 'AI Security Guide', 'license': 'unverified', 'domain': 'agent-architecture', 'summary': '从原理到实践，全面掌握大语言模型与智能体的安全攻防之道 | Master the principles and practices of LLM and AI agent security, from attacks to defenses.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_yeasy_ai_security_guide_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yeasy_ai_security_guide_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yeasy_ai_security_guide_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yeasy_ai_security_guide_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yeasy_ai_security_guide_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yeasy_ai_security_guide_available",
    "yeasy_ai_security_guide_get_info",
    "yeasy_ai_security_guide_memory_add",
    "yeasy_ai_security_guide_memory_search",
    "yeasy_ai_security_guide_run",
]
