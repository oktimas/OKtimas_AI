"""oh-my-ppt integration for OKTIMAS (245/463) — office-docs.

Upstream : https://github.com/arcsin1/oh-my-ppt
License  : Apache-2.0 (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | doc_plan | doc_structure_check | doc_export_budget | doc_field_matrix

What OKTIMAS does with it: oh-my-ppt (arcsin1) — document plan, structure/reference check and export budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10006, 'slug': 'arcsin1/oh-my-ppt', 'name': 'oh-my-ppt', 'license': 'Apache-2.0', 'domain': 'office-docs', 'summary': 'oh-my-ppt (arcsin1) — document plan, structure/reference check and export budget.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 245, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/arcsin1/oh-my-ppt'}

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


def is_arcsin1_oh_my_ppt_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def arcsin1_oh_my_ppt_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def arcsin1_oh_my_ppt_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def arcsin1_oh_my_ppt_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def arcsin1_oh_my_ppt_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_arcsin1_oh_my_ppt_available",
    "arcsin1_oh_my_ppt_get_info",
    "arcsin1_oh_my_ppt_memory_add",
    "arcsin1_oh_my_ppt_memory_search",
    "arcsin1_oh_my_ppt_run",
]
