"""Claude Code Tools integration for OKTIMAS (208 · pchalasani/claude-code-tools) — dev-toolchain.

Upstream : https://github.com/pchalasani/claude-code-tools
License  : MIT
Tier     : native-offline
Ops      : demo | toolchain_plan | version_resolve | env_matrix | hook_plan | build_cache_plan | shell_render | history_search | path_resolve | workflow_plan

What OKTIMAS does with it: Practical productivity tools for Claude Code, Codex-CLI, and similar CLI coding agents. — toolchain, environment matrix and shell/workflow plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'pchalasani/claude-code-tools', 'name': 'Claude Code Tools', 'license': 'MIT', 'domain': 'dev-toolchain', 'summary': 'Practical productivity tools for Claude Code, Codex-CLI, and similar CLI coding agents. — toolchain, environment matrix and shell/workflow plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 208, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/pchalasani/claude-code-tools', 'stars': 2046, 'language': 'Python', 'size_kb': 61762, 'default_branch': 'main', 'pushed_at': '2026-12-18T16:13:48Z', 'archived': False, 'w2': True, 'num': 10540}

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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_pchalasani_claude_code_tools_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pchalasani_claude_code_tools_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pchalasani_claude_code_tools_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pchalasani_claude_code_tools_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pchalasani_claude_code_tools_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_pchalasani_claude_code_tools_available", "pchalasani_claude_code_tools_get_info",
    "pchalasani_claude_code_tools_memory_add", "pchalasani_claude_code_tools_memory_search", "pchalasani_claude_code_tools_run",
]
