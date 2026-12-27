"""Meal Puzzle integration for OKTIMAS (4983/550) — planning.

Upstream : https://github.com/jumpersun/meal-puzzle
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | config_review

What OKTIMAS does with it: 套餐拼图 · 把每个人想吃的拼成一桌：真实麦当劳菜单、心愿组合、官方核价与按人分餐。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4983, 'slug': 'jumpersun/meal-puzzle', 'name': 'Meal Puzzle', 'license': 'MIT', 'domain': 'planning', 'summary': '套餐拼图 · 把每个人想吃的拼成一桌：真实麦当劳菜单、心愿组合、官方核价与按人分餐。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_jumpersun_meal_puzzle_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jumpersun_meal_puzzle_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jumpersun_meal_puzzle_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jumpersun_meal_puzzle_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jumpersun_meal_puzzle_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jumpersun_meal_puzzle_available",
    "jumpersun_meal_puzzle_get_info",
    "jumpersun_meal_puzzle_memory_add",
    "jumpersun_meal_puzzle_memory_search",
    "jumpersun_meal_puzzle_run",
]
