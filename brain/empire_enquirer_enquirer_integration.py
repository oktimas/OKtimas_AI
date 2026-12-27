"""enquirer integration for OKTIMAS (5650/550) — js-toolchain.

Upstream : https://github.com/enquirer/enquirer
License  : MIT
Tier     : native-offline
Ops      : demo | bundle_plan | bundle_budget | config_check

What OKTIMAS does with it: Enquirer (enquirer) — JS toolchain plan, version resolution and build-cache budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5650, 'slug': 'enquirer/enquirer', 'name': 'enquirer', 'license': 'MIT', 'domain': 'js-toolchain', 'summary': 'Enquirer (enquirer) — JS toolchain plan, version resolution and build-cache budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_enquirer_enquirer_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def enquirer_enquirer_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def enquirer_enquirer_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def enquirer_enquirer_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def enquirer_enquirer_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_enquirer_enquirer_available",
    "enquirer_enquirer_get_info",
    "enquirer_enquirer_memory_add",
    "enquirer_enquirer_memory_search",
    "enquirer_enquirer_run",
]
