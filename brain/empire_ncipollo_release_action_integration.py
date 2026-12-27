"""release-action integration for OKTIMAS (6403/550) — cicd-pipeline.

Upstream : https://github.com/ncipollo/release-action
License  : MIT
Tier     : native-offline
Ops      : demo | pipeline_plan | runner_matrix | gate_policy

What OKTIMAS does with it: release-action (ncipollo) — workflow plan, job/step graph check and runner-minute budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6403, 'slug': 'ncipollo/release-action', 'name': 'release-action', 'license': 'MIT', 'domain': 'cicd-pipeline', 'summary': 'release-action (ncipollo) — workflow plan, job/step graph check and runner-minute budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_ncipollo_release_action_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ncipollo_release_action_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ncipollo_release_action_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ncipollo_release_action_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ncipollo_release_action_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ncipollo_release_action_available",
    "ncipollo_release_action_get_info",
    "ncipollo_release_action_memory_add",
    "ncipollo_release_action_memory_search",
    "ncipollo_release_action_run",
]
