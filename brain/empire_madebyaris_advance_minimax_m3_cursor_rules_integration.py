"""Advance Minimax M3 Cursor Rules integration for OKTIMAS (4703/550) — prompt-optimization.

Upstream : https://github.com/madebyaris/advance-minimax-m3-cursor-rules
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Agentic-first Cursor Rules powered by MiniMax M3 - clarify-first prompting, interleaved thinking, and full tool orchestration for production-ready AI coding.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4703, 'slug': 'madebyaris/advance-minimax-m3-cursor-rules', 'name': 'Advance Minimax M3 Cursor Rules', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Agentic-first Cursor Rules powered by MiniMax M3 - clarify-first prompting, interleaved thinking, and full tool orchestration for production-ready AI coding.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_madebyaris_advance_minimax_m3_cursor_rules_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def madebyaris_advance_minimax_m3_cursor_rules_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def madebyaris_advance_minimax_m3_cursor_rules_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def madebyaris_advance_minimax_m3_cursor_rules_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def madebyaris_advance_minimax_m3_cursor_rules_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_madebyaris_advance_minimax_m3_cursor_rules_available",
    "madebyaris_advance_minimax_m3_cursor_rules_get_info",
    "madebyaris_advance_minimax_m3_cursor_rules_memory_add",
    "madebyaris_advance_minimax_m3_cursor_rules_memory_search",
    "madebyaris_advance_minimax_m3_cursor_rules_run",
]
