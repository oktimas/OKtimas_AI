"""anthropic-quickstarts integration for OKTIMAS (98) — computer-use.

Upstream : https://github.com/anthropics/anthropic-quickstarts
License  : MIT
Tier     : native-offline
Ops      : demo | computer_plan | action_check | vision_budget

What OKTIMAS does with it: Anthropic-quickstarts (anthropics) — computer-use task plans, GUI action checks and screen-vision budgets.

House implementation only.  The op algorithms are written from the upstream
README / paper / public API contract in the shared impl modules; no upstream
source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'anthropics/anthropic-quickstarts', 'name': 'anthropic-quickstarts', 'license': 'MIT', 'domain': 'computer-use', 'summary': 'Anthropic-quickstarts (anthropics) — computer-use task plans, GUI action checks and screen-vision budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 98, 'list_id': '168', 'source': 'user list 168 (2026-12-16)', 'flag': '', 'num': 6731, 'display_num': 98, 'url': 'https://github.com/anthropics/anthropic-quickstarts'}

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
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_anthropics_anthropic_quickstarts_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def anthropics_anthropic_quickstarts_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def anthropics_anthropic_quickstarts_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def anthropics_anthropic_quickstarts_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def anthropics_anthropic_quickstarts_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_anthropics_anthropic_quickstarts_available",
    "anthropics_anthropic_quickstarts_get_info",
    "anthropics_anthropic_quickstarts_memory_add",
    "anthropics_anthropic_quickstarts_memory_search",
    "anthropics_anthropic_quickstarts_run",
]
