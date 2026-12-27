"""Terravision integration for OKTIMAS (495 · patrickchugh/terravision) — iac-terraform.

Upstream : https://github.com/patrickchugh/terravision
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | tf_module_plan | tf_plan_review | tf_state_budget | tf_var_matrix

What OKTIMAS does with it: Cloud architecture diagrams in both directions: AI prompt or JSON to diagram, diagram to Terraform via MCP server, and Terraform to diagram via CLI or CI/CD. Using Official AWS, Azure and… — Terraform module plans, review and state budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'patrickchugh/terravision', 'name': 'Terravision', 'license': 'AGPL-3.0', 'domain': 'iac-terraform', 'summary': 'Cloud architecture diagrams in both directions: AI prompt or JSON to diagram, diagram to Terraform via MCP server, and Terraform to diagram via CLI or CI/CD. Using Official AWS, Azure and… — Terraform module plans, review and state budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0', 'link_status': 'ok', 'user_num': 495, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/patrickchugh/terravision', 'stars': 1715, 'language': 'Python', 'size_kb': 349852, 'default_branch': 'main', 'pushed_at': '2026-12-20T13:22:29Z', 'archived': False, 'w2': True, 'num': 10816}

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


def is_patrickchugh_terravision_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def patrickchugh_terravision_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def patrickchugh_terravision_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def patrickchugh_terravision_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def patrickchugh_terravision_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_patrickchugh_terravision_available", "patrickchugh_terravision_get_info",
    "patrickchugh_terravision_memory_add", "patrickchugh_terravision_memory_search", "patrickchugh_terravision_run",
]
