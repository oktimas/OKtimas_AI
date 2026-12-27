"""learn-graphql integration for OKTIMAS (8072/550) — web-framework.

Upstream : https://github.com/hasura/learn-graphql
License  : MIT
Tier     : native-offline
Ops      : demo | web_plan | route_check | web_budget

What OKTIMAS does with it: learn-graphql (hasura) — app plan, route/build check and bundle budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8072, 'slug': 'hasura/learn-graphql', 'name': 'learn-graphql', 'license': 'MIT', 'domain': 'web-framework', 'summary': 'learn-graphql (hasura) — app plan, route/build check and bundle budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_hasura_learn_graphql_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hasura_learn_graphql_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hasura_learn_graphql_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hasura_learn_graphql_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hasura_learn_graphql_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hasura_learn_graphql_available",
    "hasura_learn_graphql_get_info",
    "hasura_learn_graphql_memory_add",
    "hasura_learn_graphql_memory_search",
    "hasura_learn_graphql_run",
]
