"""CryptoTradingAgents integration for OKTIMAS (9544/550) — agent-society.

Upstream : https://github.com/Tomortec/CryptoTradingAgents
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: Multi-Agents AI LLM Crypto Financial Trading Framework. 开源多代理加密货币交易决策框架。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9544, 'slug': 'Tomortec/CryptoTradingAgents', 'name': 'CryptoTradingAgents', 'license': 'Apache-2.0', 'domain': 'agent-society', 'summary': 'Multi-Agents AI LLM Crypto Financial Trading Framework. 开源多代理加密货币交易决策框架。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_tomortec_cryptotradingagents_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tomortec_cryptotradingagents_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tomortec_cryptotradingagents_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tomortec_cryptotradingagents_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tomortec_cryptotradingagents_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tomortec_cryptotradingagents_available",
    "tomortec_cryptotradingagents_get_info",
    "tomortec_cryptotradingagents_memory_add",
    "tomortec_cryptotradingagents_memory_search",
    "tomortec_cryptotradingagents_run",
]
