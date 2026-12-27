"""Agent Shell integration for OKTIMAS (122 · xenodium/agent-shell) — editor-ide.

Upstream : https://github.com/xenodium/agent-shell
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | editor_plan | editor_plugin_check | editor_budget

What OKTIMAS does with it: Brings your favorite AI agents to Emacs, keeping you at home: familiar buffers and bindings, no terminal emulation. Powered by ACP. — editor plans, plugin checks and budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'xenodium/agent-shell', 'name': 'Agent Shell', 'license': 'GPL-3.0', 'domain': 'editor-ide', 'summary': 'Brings your favorite AI agents to Emacs, keeping you at home: familiar buffers and bindings, no terminal emulation. Powered by ACP. — editor plans, plugin checks and budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU General Public License v3.0', 'link_status': 'ok', 'user_num': 122, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/xenodium/agent-shell', 'stars': 2175, 'language': 'Emacs Lisp', 'size_kb': 8199, 'default_branch': 'main', 'pushed_at': '2026-12-19T13:47:28Z', 'archived': False, 'w2': True, 'num': 10463}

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


def is_xenodium_agent_shell_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def xenodium_agent_shell_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def xenodium_agent_shell_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def xenodium_agent_shell_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def xenodium_agent_shell_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_xenodium_agent_shell_available", "xenodium_agent_shell_get_info",
    "xenodium_agent_shell_memory_add", "xenodium_agent_shell_memory_search", "xenodium_agent_shell_run",
]
