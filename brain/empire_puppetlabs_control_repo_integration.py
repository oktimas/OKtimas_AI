"""puppetlabs/demo-control integration for OKTIMAS (6987/550) — iac-terraform.

Upstream : https://github.com/puppetlabs/control-repo
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | tf_module_plan | tf_plan_review | tf_state_budget | tf_var_matrix

What OKTIMAS does with it: Demo Control (puppetlabs) — module plans, plan-review checks and cost budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6987, 'slug': 'puppetlabs/control-repo', 'name': 'puppetlabs/demo-control', 'license': 'Apache-2.0', 'domain': 'iac-terraform', 'summary': 'Demo Control (puppetlabs) — module plans, plan-review checks and cost budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_puppetlabs_control_repo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def puppetlabs_control_repo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def puppetlabs_control_repo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def puppetlabs_control_repo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def puppetlabs_control_repo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_puppetlabs_control_repo_available",
    "puppetlabs_control_repo_get_info",
    "puppetlabs_control_repo_memory_add",
    "puppetlabs_control_repo_memory_search",
    "puppetlabs_control_repo_run",
]
