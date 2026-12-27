"""Smart Drawio Next integration for OKTIMAS (11332/550) — prompt-optimization.

Upstream : https://github.com/yunshenwuchuxun/smart-drawio-next
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Editable Draw.io diagrams for research and architecture: Next.js web app, Agent Skill, and local MCP server.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 11332, 'slug': 'yunshenwuchuxun/smart-drawio-next', 'name': 'Smart Drawio Next', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Editable Draw.io diagrams for research and architecture: Next.js web app, Agent Skill, and local MCP server.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_yunshenwuchuxun_smart_drawio_next_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yunshenwuchuxun_smart_drawio_next_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yunshenwuchuxun_smart_drawio_next_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yunshenwuchuxun_smart_drawio_next_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yunshenwuchuxun_smart_drawio_next_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yunshenwuchuxun_smart_drawio_next_available",
    "yunshenwuchuxun_smart_drawio_next_get_info",
    "yunshenwuchuxun_smart_drawio_next_memory_add",
    "yunshenwuchuxun_smart_drawio_next_memory_search",
    "yunshenwuchuxun_smart_drawio_next_run",
]
