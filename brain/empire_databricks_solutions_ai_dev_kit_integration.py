"""AI Dev Kit integration for OKTIMAS (234 · databricks-solutions/ai-dev-kit) — data-platform.

Upstream : https://github.com/databricks-solutions/ai-dev-kit
License  : NOASSERTION (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | partition_plan | compaction_plan | table_design | query_cost

What OKTIMAS does with it: Databricks Toolkit for Coding Agents provided by Field Engineering — partition, compaction and table-design plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'databricks-solutions/ai-dev-kit', 'name': 'AI Dev Kit', 'license': 'NOASSERTION', 'domain': 'data-platform', 'summary': 'Databricks Toolkit for Coding Agents provided by Field Engineering — partition, compaction and table-design plans.', 'extra_ops': [], 'license_verified': False, 'license_detail': '## DB license', 'link_status': 'ok', 'user_num': 234, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/databricks-solutions/ai-dev-kit', 'stars': 2010, 'language': 'Python', 'size_kb': 6252, 'default_branch': 'main', 'pushed_at': '2026-12-01T15:11:46Z', 'archived': False, 'w2': True, 'num': 10565}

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


def is_databricks_solutions_ai_dev_kit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def databricks_solutions_ai_dev_kit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def databricks_solutions_ai_dev_kit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def databricks_solutions_ai_dev_kit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def databricks_solutions_ai_dev_kit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_databricks_solutions_ai_dev_kit_available", "databricks_solutions_ai_dev_kit_get_info",
    "databricks_solutions_ai_dev_kit_memory_add", "databricks_solutions_ai_dev_kit_memory_search", "databricks_solutions_ai_dev_kit_run",
]
