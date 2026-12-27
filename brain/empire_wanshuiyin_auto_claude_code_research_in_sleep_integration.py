"""Auto Claude Code Research In Sleep integration for OKTIMAS (9986/550) — prompt-optimization.

Upstream : https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: ARIS ⚔️ (Auto-Research-In-Sleep) — Lightweight Markdown-only skills for autonomous ML research: cross-model review loops, idea discovery, and experiment automation. No framework, no lock-in — works with Claude Code, Codex, OpenClaw, or any….

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9986, 'slug': 'wanshuiyin/Auto-claude-code-research-in-sleep', 'name': 'Auto Claude Code Research In Sleep', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'ARIS ⚔️ (Auto-Research-In-Sleep) — Lightweight Markdown-only skills for autonomous ML research: cross-model review loops, idea discovery, and experiment automation. No framework, no lock-in — works with Claude Code, Codex, OpenClaw, or any….', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_wanshuiyin_auto_claude_code_research_in_sleep_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def wanshuiyin_auto_claude_code_research_in_sleep_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def wanshuiyin_auto_claude_code_research_in_sleep_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def wanshuiyin_auto_claude_code_research_in_sleep_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def wanshuiyin_auto_claude_code_research_in_sleep_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_wanshuiyin_auto_claude_code_research_in_sleep_available",
    "wanshuiyin_auto_claude_code_research_in_sleep_get_info",
    "wanshuiyin_auto_claude_code_research_in_sleep_memory_add",
    "wanshuiyin_auto_claude_code_research_in_sleep_memory_search",
    "wanshuiyin_auto_claude_code_research_in_sleep_run",
]
