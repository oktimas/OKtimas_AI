"""CozyClay integration for OKTIMAS (363 · HaD0Yun/CozyClay) — 3d-cad.

Upstream : https://github.com/HaD0Yun/CozyClay
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | mesh_plan | cad_format_check | cad_export_plan

What OKTIMAS does with it: Open source previs software in the browser: block a scene, pose characters, author camera moves and cuts, then take the same shots to an AI video model. CozyClay Desktop (Mac app) is a… — mesh plans, CAD format checks and export plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'HaD0Yun/CozyClay', 'name': 'CozyClay', 'license': 'AGPL-3.0', 'domain': '3d-cad', 'summary': 'Open source previs software in the browser: block a scene, pose characters, author camera moves and cuts, then take the same shots to an AI video model. CozyClay Desktop (Mac app) is a… — mesh plans, CAD format checks and export plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0', 'link_status': 'ok', 'user_num': 363, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/HaD0Yun/CozyClay', 'stars': 1775, 'language': 'JavaScript', 'size_kb': 398395, 'default_branch': 'main', 'pushed_at': '2026-12-20T04:45:03Z', 'archived': False, 'w2': True, 'num': 10688}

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


def is_had0yun_cozyclay_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def had0yun_cozyclay_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def had0yun_cozyclay_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def had0yun_cozyclay_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def had0yun_cozyclay_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_had0yun_cozyclay_available", "had0yun_cozyclay_get_info",
    "had0yun_cozyclay_memory_add", "had0yun_cozyclay_memory_search", "had0yun_cozyclay_run",
]
