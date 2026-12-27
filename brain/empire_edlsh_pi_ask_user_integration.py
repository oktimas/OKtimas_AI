"""Pi Ask User integration for OKTIMAS (6947/550) — agent-architecture.

Upstream : https://github.com/edlsh/pi-ask-user
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Interactive decision-gating extension for pi — lets AI agents ask users questions with multiple-choice and freeform answers.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6947, 'slug': 'edlsh/pi-ask-user', 'name': 'Pi Ask User', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Interactive decision-gating extension for pi — lets AI agents ask users questions with multiple-choice and freeform answers.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_edlsh_pi_ask_user_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def edlsh_pi_ask_user_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def edlsh_pi_ask_user_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def edlsh_pi_ask_user_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def edlsh_pi_ask_user_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_edlsh_pi_ask_user_available",
    "edlsh_pi_ask_user_get_info",
    "edlsh_pi_ask_user_memory_add",
    "edlsh_pi_ask_user_memory_search",
    "edlsh_pi_ask_user_run",
]
