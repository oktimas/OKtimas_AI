"""Anyquery integration for OKTIMAS (414 · julien040/anyquery) — data-cli.

Upstream : https://github.com/julien040/anyquery
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | query_plan_cli | csv_profile | json_query_plan | table_transform_plan

What OKTIMAS does with it: One SQL interface for 60+ tools (e.g., GitHub, Notion, Airtable). Plug into any LLM through MCP. — query plans, CSV profiling and table transforms.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'julien040/anyquery', 'name': 'Anyquery', 'license': 'AGPL-3.0', 'domain': 'data-cli', 'summary': 'One SQL interface for 60+ tools (e.g., GitHub, Notion, Airtable). Plug into any LLM through MCP. — query plans, CSV profiling and table transforms.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU Affero GPL v3', 'link_status': 'ok', 'user_num': 414, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/julien040/anyquery', 'stars': 1795, 'language': 'Go', 'size_kb': 87747, 'default_branch': 'main', 'pushed_at': '2026-10-08T18:53:36Z', 'archived': False, 'w2': True, 'num': 10736}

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


def is_julien040_anyquery_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def julien040_anyquery_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def julien040_anyquery_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def julien040_anyquery_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def julien040_anyquery_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_julien040_anyquery_available", "julien040_anyquery_get_info",
    "julien040_anyquery_memory_add", "julien040_anyquery_memory_search", "julien040_anyquery_run",
]
