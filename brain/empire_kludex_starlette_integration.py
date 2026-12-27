"""encode/demo-starlette integration for OKTIMAS (6936/550) — web-framework-python.

Upstream : https://github.com/Kludex/starlette
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | pyweb_plan | asgi_check | pyweb_budget

What OKTIMAS does with it: Demo Starlette (Kludex) — Python service plans, route/ASGI checks and worker budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6936, 'slug': 'Kludex/starlette', 'name': 'encode/demo-starlette', 'license': 'BSD-3-Clause', 'domain': 'web-framework-python', 'summary': 'Demo Starlette (Kludex) — Python service plans, route/ASGI checks and worker budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE.md)'}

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


def is_kludex_starlette_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kludex_starlette_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kludex_starlette_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kludex_starlette_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kludex_starlette_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_kludex_starlette_available",
    "kludex_starlette_get_info",
    "kludex_starlette_memory_add",
    "kludex_starlette_memory_search",
    "kludex_starlette_run",
]
