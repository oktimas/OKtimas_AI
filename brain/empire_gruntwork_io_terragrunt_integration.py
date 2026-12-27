"""terragrunt integration for OKTIMAS (8163/550) — iac-terraform.

Upstream : https://github.com/gruntwork-io/terragrunt
License  : MIT
Tier     : native-offline
Ops      : demo | tf_module_plan | tf_plan_review | tf_state_budget | tf_var_matrix

What OKTIMAS does with it: terragrunt (gruntwork-io) — resource graph, state/plan review, drift check and blast-radius estimate.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8163, 'slug': 'gruntwork-io/terragrunt', 'name': 'terragrunt', 'license': 'MIT', 'domain': 'iac-terraform', 'summary': 'terragrunt (gruntwork-io) — resource graph, state/plan review, drift check and blast-radius estimate.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.txt)'}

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


def is_gruntwork_io_terragrunt_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def gruntwork_io_terragrunt_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def gruntwork_io_terragrunt_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def gruntwork_io_terragrunt_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def gruntwork_io_terragrunt_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_gruntwork_io_terragrunt_available",
    "gruntwork_io_terragrunt_get_info",
    "gruntwork_io_terragrunt_memory_add",
    "gruntwork_io_terragrunt_memory_search",
    "gruntwork_io_terragrunt_run",
]
