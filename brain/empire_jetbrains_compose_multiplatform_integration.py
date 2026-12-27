"""compose-multiplatform integration for OKTIMAS (4600/550) — mobile-framework.

Upstream : https://github.com/JetBrains/compose-multiplatform
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | mobileapp_plan | platform_check | mobileapp_budget

What OKTIMAS does with it: compose-multiplatform (JetBrains) — app architecture plans, platform-config checks and build budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4600, 'slug': 'JetBrains/compose-multiplatform', 'name': 'compose-multiplatform', 'license': 'Apache-2.0', 'domain': 'mobile-framework', 'summary': 'compose-multiplatform (JetBrains) — app architecture plans, platform-config checks and build budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'no license file: license file is empty'}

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


def is_jetbrains_compose_multiplatform_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jetbrains_compose_multiplatform_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jetbrains_compose_multiplatform_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jetbrains_compose_multiplatform_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jetbrains_compose_multiplatform_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jetbrains_compose_multiplatform_available",
    "jetbrains_compose_multiplatform_get_info",
    "jetbrains_compose_multiplatform_memory_add",
    "jetbrains_compose_multiplatform_memory_search",
    "jetbrains_compose_multiplatform_run",
]
