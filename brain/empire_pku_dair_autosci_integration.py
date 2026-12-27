"""AutoSci integration for OKTIMAS (454 · PKU-DAIR/AutoSci) — agent-sdk.

Upstream : https://github.com/PKU-DAIR/AutoSci
License  : MIT
Tier     : native-offline
Ops      : demo | agent_spec | tool_schema | handoff_plan | agent_cost_plan

What OKTIMAS does with it: AutoSci: Your Personal Research Agent — an AI partner that remembers all of your research. (https://autosci.pkudair.site | arXiv:2605.31468) — agent spec, tool schema and handoff planning.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'PKU-DAIR/AutoSci', 'name': 'AutoSci', 'license': 'MIT', 'domain': 'agent-sdk', 'summary': 'AutoSci: Your Personal Research Agent — an AI partner that remembers all of your research. (https://autosci.pkudair.site | arXiv:2605.31468) — agent spec, tool schema and handoff planning.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 454, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/PKU-DAIR/AutoSci', 'stars': 1758, 'language': 'Python', 'size_kb': 24127, 'default_branch': 'main', 'pushed_at': '2026-12-14T09:03:29Z', 'archived': False, 'w2': True, 'num': 10775}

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


def is_pku_dair_autosci_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pku_dair_autosci_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pku_dair_autosci_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pku_dair_autosci_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pku_dair_autosci_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_pku_dair_autosci_available", "pku_dair_autosci_get_info",
    "pku_dair_autosci_memory_add", "pku_dair_autosci_memory_search", "pku_dair_autosci_run",
]
