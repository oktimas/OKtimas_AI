"""kimi-code integration for OKTIMAS (9555/550) — agent-sdk.

Upstream : https://github.com/MoonshotAI/kimi-code
License  : MIT
Tier     : native-offline
Ops      : demo | agent_spec | tool_schema | handoff_plan | agent_cost_plan

What OKTIMAS does with it: Kimi-code (MoonshotAI) — SDK/UI integration planning over the public agent API.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9555, 'slug': 'MoonshotAI/kimi-code', 'name': 'kimi-code', 'license': 'MIT', 'domain': 'agent-sdk', 'summary': 'Kimi-code (MoonshotAI) — SDK/UI integration planning over the public agent API.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_moonshotai_kimi_code_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def moonshotai_kimi_code_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def moonshotai_kimi_code_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def moonshotai_kimi_code_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def moonshotai_kimi_code_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_moonshotai_kimi_code_available",
    "moonshotai_kimi_code_get_info",
    "moonshotai_kimi_code_memory_add",
    "moonshotai_kimi_code_memory_search",
    "moonshotai_kimi_code_run",
]
