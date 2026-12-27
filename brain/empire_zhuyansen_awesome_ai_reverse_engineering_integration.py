"""Awesome AI Reverse Engineering integration for OKTIMAS (6821/550) — prompt-optimization.

Upstream : https://github.com/zhuyansen/awesome-ai-reverse-engineering
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Open-source AI reverse engineering tools for coding agents: Ghidra MCP, IDA Pro MCP, jadx, Frida, skills and REA. 122 repos, each read and security-graded. EN + 中文.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6821, 'slug': 'zhuyansen/awesome-ai-reverse-engineering', 'name': 'Awesome AI Reverse Engineering', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': 'Open-source AI reverse engineering tools for coding agents: Ghidra MCP, IDA Pro MCP, jadx, Frida, skills and REA. 122 repos, each read and security-graded. EN + 中文.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_zhuyansen_awesome_ai_reverse_engineering_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zhuyansen_awesome_ai_reverse_engineering_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zhuyansen_awesome_ai_reverse_engineering_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zhuyansen_awesome_ai_reverse_engineering_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zhuyansen_awesome_ai_reverse_engineering_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zhuyansen_awesome_ai_reverse_engineering_available",
    "zhuyansen_awesome_ai_reverse_engineering_get_info",
    "zhuyansen_awesome_ai_reverse_engineering_memory_add",
    "zhuyansen_awesome_ai_reverse_engineering_memory_search",
    "zhuyansen_awesome_ai_reverse_engineering_run",
]
