"""Awesome Gemini CLI Subagents integration for OKTIMAS (6842/550) — benchmark.

Upstream : https://github.com/JosephHampton/awesome-gemini-cli-subagents
License  : CC0-1.0
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: 81 production-ready subagents for Gemini CLI and Antigravity CLI: code review, security, testing, DevOps, data/AI and language experts. One-line install, validated in CI.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6842, 'slug': 'JosephHampton/awesome-gemini-cli-subagents', 'name': 'Awesome Gemini CLI Subagents', 'license': 'CC0-1.0', 'domain': 'benchmark', 'summary': '81 production-ready subagents for Gemini CLI and Antigravity CLI: code review, security, testing, DevOps, data/AI and language experts. One-line install, validated in CI.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Creative Commons Zero v1.0 Universal'}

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


def is_josephhampton_awesome_gemini_cli_subagents_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def josephhampton_awesome_gemini_cli_subagents_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def josephhampton_awesome_gemini_cli_subagents_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def josephhampton_awesome_gemini_cli_subagents_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def josephhampton_awesome_gemini_cli_subagents_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_josephhampton_awesome_gemini_cli_subagents_available",
    "josephhampton_awesome_gemini_cli_subagents_get_info",
    "josephhampton_awesome_gemini_cli_subagents_memory_add",
    "josephhampton_awesome_gemini_cli_subagents_memory_search",
    "josephhampton_awesome_gemini_cli_subagents_run",
]
