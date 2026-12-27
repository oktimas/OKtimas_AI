"""laminas/demo integration for OKTIMAS (6935/550) — web-framework-ruby-php.

Upstream : https://github.com/laminas/laminas-code
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | rubyp_plan | rack_check | rubyp_budget

What OKTIMAS does with it: Demo (laminas) — Ruby/PHP app plans, route/ORM checks and request budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6935, 'slug': 'laminas/laminas-code', 'name': 'laminas/demo', 'license': 'BSD-3-Clause', 'domain': 'web-framework-ruby-php', 'summary': 'Demo (laminas) — Ruby/PHP app plans, route/ORM checks and request budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE.md)'}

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


def is_laminas_laminas_code_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def laminas_laminas_code_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def laminas_laminas_code_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def laminas_laminas_code_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def laminas_laminas_code_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_laminas_laminas_code_available",
    "laminas_laminas_code_get_info",
    "laminas_laminas_code_memory_add",
    "laminas_laminas_code_memory_search",
    "laminas_laminas_code_run",
]
