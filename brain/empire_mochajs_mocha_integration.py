"""mocha integration for OKTIMAS (4131/550) — js-toolchain.

Upstream : https://github.com/mochajs/mocha
License  : MIT
Tier     : native-offline
Ops      : demo | bundle_plan | bundle_budget | config_check

What OKTIMAS does with it: Mocha (mochajs) — build plans, bundle-size budgets and config checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4131, 'slug': 'mochajs/mocha', 'name': 'mocha', 'license': 'MIT', 'domain': 'js-toolchain', 'summary': 'Mocha (mochajs) — build plans, bundle-size budgets and config checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_mochajs_mocha_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mochajs_mocha_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mochajs_mocha_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mochajs_mocha_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mochajs_mocha_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mochajs_mocha_available",
    "mochajs_mocha_get_info",
    "mochajs_mocha_memory_add",
    "mochajs_mocha_memory_search",
    "mochajs_mocha_run",
]
