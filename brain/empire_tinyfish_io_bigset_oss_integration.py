"""Bigset Oss integration for OKTIMAS (493 · tinyfish-io/bigset-oss) — data-platform.

Upstream : https://github.com/tinyfish-io/bigset-oss
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | partition_plan | compaction_plan | table_design | query_cost

What OKTIMAS does with it: Open-source BigSet — self-hostable live datasets populated by TinyFish web agents — partition, compaction and table-design plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'tinyfish-io/bigset-oss', 'name': 'Bigset Oss', 'license': 'AGPL-3.0', 'domain': 'data-platform', 'summary': 'Open-source BigSet — self-hostable live datasets populated by TinyFish web agents — partition, compaction and table-design plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0', 'link_status': 'ok', 'user_num': 493, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/tinyfish-io/bigset-oss', 'stars': 1714, 'language': 'TypeScript', 'size_kb': 15992, 'default_branch': 'main', 'pushed_at': '2026-12-01T18:29:42Z', 'archived': False, 'w2': True, 'num': 10814}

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


def is_tinyfish_io_bigset_oss_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tinyfish_io_bigset_oss_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tinyfish_io_bigset_oss_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tinyfish_io_bigset_oss_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tinyfish_io_bigset_oss_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_tinyfish_io_bigset_oss_available", "tinyfish_io_bigset_oss_get_info",
    "tinyfish_io_bigset_oss_memory_add", "tinyfish_io_bigset_oss_memory_search", "tinyfish_io_bigset_oss_run",
]
