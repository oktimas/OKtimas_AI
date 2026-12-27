"""Mini Harness integration for OKTIMAS (9539/550) — prompt-optimization.

Upstream : https://github.com/phuryn/mini-harness
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: An agent harness built for teaching: a ~1,400-line Python core with goal mode, permissions, skills, MCP, editors over ACP, GPT on your ChatGPT plan, and Claude's server-side compaction.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9539, 'slug': 'phuryn/mini-harness', 'name': 'Mini Harness', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': "An agent harness built for teaching: a ~1,400-line Python core with goal mode, permissions, skills, MCP, editors over ACP, GPT on your ChatGPT plan, and Claude's server-side compaction.", 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_phuryn_mini_harness_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def phuryn_mini_harness_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def phuryn_mini_harness_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def phuryn_mini_harness_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def phuryn_mini_harness_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_phuryn_mini_harness_available",
    "phuryn_mini_harness_get_info",
    "phuryn_mini_harness_memory_add",
    "phuryn_mini_harness_memory_search",
    "phuryn_mini_harness_run",
]
