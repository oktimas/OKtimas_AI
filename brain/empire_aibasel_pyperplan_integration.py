"""pyperplan integration for OKTIMAS (326/550) — planning.

Upstream : https://github.com/aibasel/pyperplan
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | pddl_plan | plan | dag | score | config_review

What OKTIMAS does with it: simple PDDL planner; OKTIMAS gets heuristic plan search.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 326, 'slug': 'aibasel/pyperplan', 'name': 'pyperplan', 'license': 'GPL-3.0', 'domain': 'planning', 'summary': 'simple PDDL planner; OKTIMAS gets heuristic plan search.', 'extra_ops': ['pddl_plan', 'plan', 'dag'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from COPYING)'}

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


def is_aibasel_pyperplan_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aibasel_pyperplan_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aibasel_pyperplan_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aibasel_pyperplan_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aibasel_pyperplan_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_aibasel_pyperplan_available",
    "aibasel_pyperplan_get_info",
    "aibasel_pyperplan_memory_add",
    "aibasel_pyperplan_memory_search",
    "aibasel_pyperplan_run",
]
