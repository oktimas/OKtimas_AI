"""Sidekick integration for OKTIMAS (87/463) — desktop-automation.

Upstream : https://github.com/johnbean393/Sidekick
License  : MIT (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | action_plan | window_map | selector_strategy | risk_check

What OKTIMAS does with it: Sidekick (johnbean393) — automation plan, permission/selector check and step budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9865, 'slug': 'johnbean393/Sidekick', 'name': 'Sidekick', 'license': 'MIT', 'domain': 'desktop-automation', 'summary': 'Sidekick (johnbean393) — automation plan, permission/selector check and step budget.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 87, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/johnbean393/Sidekick'}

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


def is_johnbean393_sidekick_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def johnbean393_sidekick_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def johnbean393_sidekick_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def johnbean393_sidekick_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def johnbean393_sidekick_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_johnbean393_sidekick_available",
    "johnbean393_sidekick_get_info",
    "johnbean393_sidekick_memory_add",
    "johnbean393_sidekick_memory_search",
    "johnbean393_sidekick_run",
]
