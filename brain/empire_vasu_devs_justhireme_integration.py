"""JustHireMe integration for OKTIMAS (37 · vasu-devs/JustHireMe) — agent-workflow.

Upstream : https://github.com/vasu-devs/JustHireMe
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | spec_plan | acceptance_check | iteration_plan | agent_cost_plan

What OKTIMAS does with it: Local-first AI job intelligence workbench for scraping roles, ranking fit, and generating tailored application materials. — spec plans, acceptance checks and iteration budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'vasu-devs/JustHireMe', 'name': 'JustHireMe', 'license': 'AGPL-3.0', 'domain': 'agent-workflow', 'summary': 'Local-first AI job intelligence workbench for scraping roles, ranking fit, and generating tailored application materials. — spec plans, acceptance checks and iteration budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0', 'link_status': 'ok', 'user_num': 37, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/vasu-devs/JustHireMe', 'stars': 2293, 'language': 'Python', 'size_kb': 60560, 'default_branch': 'main', 'pushed_at': '2026-12-20T00:20:56Z', 'archived': False, 'w2': True, 'num': 10385}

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


def is_vasu_devs_justhireme_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vasu_devs_justhireme_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vasu_devs_justhireme_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vasu_devs_justhireme_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vasu_devs_justhireme_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_vasu_devs_justhireme_available", "vasu_devs_justhireme_get_info",
    "vasu_devs_justhireme_memory_add", "vasu_devs_justhireme_memory_search", "vasu_devs_justhireme_run",
]
