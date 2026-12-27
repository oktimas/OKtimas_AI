"""llm-agents.nix integration for OKTIMAS (480/463) — dev-toolchain.

Upstream : https://github.com/numtide/llm-agents.nix
License  : MIT (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | toolchain_plan | version_resolve | env_matrix | hook_plan | build_cache_plan | shell_render | history_search | path_resolve | workflow_plan

What OKTIMAS does with it: llm-agents.nix (numtide) — toolchain plan, config/integration check and run budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10231, 'slug': 'numtide/llm-agents.nix', 'name': 'llm-agents.nix', 'license': 'MIT', 'domain': 'dev-toolchain', 'summary': 'llm-agents.nix (numtide) — toolchain plan, config/integration check and run budget.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 480, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/numtide/llm-agents.nix'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "license_source": SPEC.get("license_source", "none"),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_numtide_llm_agents_nix_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def numtide_llm_agents_nix_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def numtide_llm_agents_nix_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def numtide_llm_agents_nix_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def numtide_llm_agents_nix_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_numtide_llm_agents_nix_available",
    "numtide_llm_agents_nix_get_info",
    "numtide_llm_agents_nix_memory_add",
    "numtide_llm_agents_nix_memory_search",
    "numtide_llm_agents_nix_run",
]
