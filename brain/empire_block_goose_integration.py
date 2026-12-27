"""goose integration for OKTIMAS (216) — inference-serving.

Upstream : https://github.com/block/goose
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | capacity | quant_plan | config_review

What OKTIMAS does with it: Goose (block) — local/remote model serving plans, kernel checks and load budgets.

House implementation only.  The op algorithms are written from the upstream
README / paper / public API contract in the shared impl modules; no upstream
source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'block/goose', 'name': 'goose', 'license': 'Apache-2.0', 'domain': 'inference-serving', 'summary': 'Goose (block) — local/remote model serving plans, kernel checks and load budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)', 'link_status': 'ok', 'user_num': 216, 'list_id': '650b', 'source': 'user list 650b (2026-12-10)', 'flag': '', 'num': 4993, 'license_source': 'file', 'display_num': 216, 'url': 'https://github.com/block/goose'}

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


def is_block_goose_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def block_goose_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def block_goose_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def block_goose_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def block_goose_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_block_goose_available",
    "block_goose_get_info",
    "block_goose_memory_add",
    "block_goose_memory_search",
    "block_goose_run",
]
