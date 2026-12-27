"""starlette integration for OKTIMAS (885/540) — web-framework.

Upstream : https://github.com/encode/starlette
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | web_plan | route_check | web_budget

What OKTIMAS does with it: Starlette (encode) — service plans, route/API checks and capacity budgets.

House implementation only.  The op algorithms are written from the upstream
README / paper / public API contract in the shared impl modules; no upstream
source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'encode/starlette', 'name': 'starlette', 'license': 'BSD-3-Clause', 'domain': 'web-framework', 'summary': 'Starlette (encode) — service plans, route/API checks and capacity budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'BSD 3-Clause "New" or "Revised" License', 'link_status': 'ok', 'user_num': 885, 'list_id': '948', 'source': 'user list 948 (2026-12-10)', 'flag': '', 'num': 3029, 'url': 'https://github.com/encode/starlette'}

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


def is_encode_starlette_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def encode_starlette_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def encode_starlette_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def encode_starlette_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def encode_starlette_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_encode_starlette_available",
    "encode_starlette_get_info",
    "encode_starlette_memory_add",
    "encode_starlette_memory_search",
    "encode_starlette_run",
]
