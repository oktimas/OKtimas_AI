"""Terminal RSI integration for OKTIMAS (6643/550) — self-improvement.

Upstream : https://github.com/jyyang26/Terminal-RSI
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | islands | mutations | fitness_gate | score | compress

What OKTIMAS does with it: Official Codebase of "Terminal-RSI: Recursive Self-Improving Terminal Agents via Recursive Self-Rewrite and Policy-Refine".

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6643, 'slug': 'jyyang26/Terminal-RSI', 'name': 'Terminal RSI', 'license': 'Apache-2.0', 'domain': 'self-improvement', 'summary': 'Official Codebase of "Terminal-RSI: Recursive Self-Improving Terminal Agents via Recursive Self-Rewrite and Policy-Refine".', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_jyyang26_terminal_rsi_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jyyang26_terminal_rsi_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jyyang26_terminal_rsi_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jyyang26_terminal_rsi_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jyyang26_terminal_rsi_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jyyang26_terminal_rsi_available",
    "jyyang26_terminal_rsi_get_info",
    "jyyang26_terminal_rsi_memory_add",
    "jyyang26_terminal_rsi_memory_search",
    "jyyang26_terminal_rsi_run",
]
