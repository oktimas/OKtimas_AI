"""RazorConsole integration for OKTIMAS (463 · RazorConsole/RazorConsole) — terminal-shell.

Upstream : https://github.com/RazorConsole/RazorConsole
License  : MIT
Tier     : native-offline
Ops      : demo | shell_plan | rc_check | shell_budget

What OKTIMAS does with it: Build agentic TUI applications with .NET Razor and Spectre.Console — shell plans, rc checks and budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'RazorConsole/RazorConsole', 'name': 'RazorConsole', 'license': 'MIT', 'domain': 'terminal-shell', 'summary': 'Build agentic TUI applications with .NET Razor and Spectre.Console — shell plans, rc checks and budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 463, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/RazorConsole/RazorConsole', 'stars': 1744, 'language': 'C#', 'size_kb': 56321, 'default_branch': 'main', 'pushed_at': '2026-12-18T20:02:09Z', 'archived': False, 'w2': True, 'num': 10784}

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


def is_razorconsole_razorconsole_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def razorconsole_razorconsole_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def razorconsole_razorconsole_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def razorconsole_razorconsole_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def razorconsole_razorconsole_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_razorconsole_razorconsole_available", "razorconsole_razorconsole_get_info",
    "razorconsole_razorconsole_memory_add", "razorconsole_razorconsole_memory_search", "razorconsole_razorconsole_run",
]
