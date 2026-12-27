"""Iran MCP integration for OKTIMAS (10868/550) — prompt-optimization.

Upstream : https://github.com/sepehr071/iran-mcp
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 147 MCP servers, 1,426 tools and 29 Claude Code bundles for Iranian websites. Compare prices on Digikala and Torob, search Divar, find stays on Jajiga and explore research on Noormags. Includes 147 Agent Skills with Persian and English…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10868, 'slug': 'sepehr071/iran-mcp', 'name': 'Iran MCP', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': '147 MCP servers, 1,426 tools and 29 Claude Code bundles for Iranian websites. Compare prices on Digikala and Torob, search Divar, find stays on Jajiga and explore research on Noormags. Includes 147 Agent Skills with Persian and English…', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_sepehr071_iran_mcp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sepehr071_iran_mcp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sepehr071_iran_mcp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sepehr071_iran_mcp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sepehr071_iran_mcp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sepehr071_iran_mcp_available",
    "sepehr071_iran_mcp_get_info",
    "sepehr071_iran_mcp_memory_add",
    "sepehr071_iran_mcp_memory_search",
    "sepehr071_iran_mcp_run",
]
