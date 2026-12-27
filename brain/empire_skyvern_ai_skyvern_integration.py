"""Skyvern integration for OKTIMAS (5337/550) — browser-automation.

Upstream : https://github.com/Skyvern-AI/skyvern
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | automation_plan | stealth_check | session_budget

What OKTIMAS does with it: Skyvern (Skyvern-AI) — automation step plan, selector robustness and stealth/session budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5337, 'slug': 'Skyvern-AI/skyvern', 'name': 'Skyvern', 'license': 'AGPL-3.0', 'domain': 'browser-automation', 'summary': 'Skyvern (Skyvern-AI) — automation step plan, selector robustness and stealth/session budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_skyvern_ai_skyvern_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def skyvern_ai_skyvern_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def skyvern_ai_skyvern_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def skyvern_ai_skyvern_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def skyvern_ai_skyvern_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_skyvern_ai_skyvern_available",
    "skyvern_ai_skyvern_get_info",
    "skyvern_ai_skyvern_memory_add",
    "skyvern_ai_skyvern_memory_search",
    "skyvern_ai_skyvern_run",
]
