"""Oxideterm integration for OKTIMAS (61 · AnalyseDeCircuit/oxideterm) — terminal-shell.

Upstream : https://github.com/AnalyseDeCircuit/oxideterm
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | shell_plan | rc_check | shell_budget

What OKTIMAS does with it: A high-performance terminal emulator and SSH client. More sessions, less memory. — shell plans, rc checks and budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'AnalyseDeCircuit/oxideterm', 'name': 'Oxideterm', 'license': 'GPL-3.0', 'domain': 'terminal-shell', 'summary': 'A high-performance terminal emulator and SSH client. More sessions, less memory. — shell plans, rc checks and budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU General Public License v3.0', 'link_status': 'ok', 'user_num': 61, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/AnalyseDeCircuit/oxideterm', 'stars': 2402, 'language': 'Rust', 'size_kb': 302024, 'default_branch': 'main', 'pushed_at': '2026-12-20T13:21:22Z', 'archived': False, 'w2': True, 'num': 10405}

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


def is_analysedecircuit_oxideterm_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def analysedecircuit_oxideterm_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def analysedecircuit_oxideterm_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def analysedecircuit_oxideterm_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def analysedecircuit_oxideterm_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_analysedecircuit_oxideterm_available", "analysedecircuit_oxideterm_get_info",
    "analysedecircuit_oxideterm_memory_add", "analysedecircuit_oxideterm_memory_search", "analysedecircuit_oxideterm_run",
]
