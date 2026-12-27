"""Klee integration for OKTIMAS (399 · signerlabs/Klee) — model-family.

Upstream : https://github.com/signerlabs/Klee
License  : unverified (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: A native macOS AI chat app powered by MLX. 100% local inference on Apple Silicon, no cloud required. Built with ShipSwift. — model cards, config review and quant plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'signerlabs/Klee', 'name': 'Klee', 'license': 'unverified', 'domain': 'model-family', 'summary': 'A native macOS AI chat app powered by MLX. 100% local inference on Apple Silicon, no cloud required. Built with ShipSwift. — model cards, config review and quant plans.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'no licence metadata and no LICENSE file', 'link_status': 'unknown', 'user_num': 399, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/signerlabs/Klee', 'stars': 1818, 'language': 'Swift', 'size_kb': 29070, 'default_branch': 'main', 'pushed_at': '2026-11-25T14:44:27Z', 'archived': False, 'w2': True, 'num': 10722}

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


def is_signerlabs_klee_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def signerlabs_klee_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def signerlabs_klee_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def signerlabs_klee_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def signerlabs_klee_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_signerlabs_klee_available", "signerlabs_klee_get_info",
    "signerlabs_klee_memory_add", "signerlabs_klee_memory_search", "signerlabs_klee_run",
]
