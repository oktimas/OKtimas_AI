"""please integration for OKTIMAS (4444/550) — build-package.

Upstream : https://github.com/thought-machine/please
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | build_plan | build_manifest_check | build_budget

What OKTIMAS does with it: please (thought-machine) — build-system plans, manifest checks and build-time budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4444, 'slug': 'thought-machine/please', 'name': 'please', 'license': 'Apache-2.0', 'domain': 'build-package', 'summary': 'please (thought-machine) — build-system plans, manifest checks and build-time budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_thought_machine_please_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def thought_machine_please_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def thought_machine_please_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def thought_machine_please_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def thought_machine_please_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_thought_machine_please_available",
    "thought_machine_please_get_info",
    "thought_machine_please_memory_add",
    "thought_machine_please_memory_search",
    "thought_machine_please_run",
]
