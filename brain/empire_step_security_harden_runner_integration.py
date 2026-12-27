"""step-security/harden-runner integration for OKTIMAS (9167/550) — supply-chain.

Upstream : https://github.com/step-security/harden-runner
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | sbom_plan | vuln_match | policy_gate

What OKTIMAS does with it: harden-runner (step-security) — SBOM plans, vulnerability matching and policy gates.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9167, 'slug': 'step-security/harden-runner', 'name': 'step-security/harden-runner', 'license': 'Apache-2.0', 'domain': 'supply-chain', 'summary': 'harden-runner (step-security) — SBOM plans, vulnerability matching and policy gates.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_step_security_harden_runner_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def step_security_harden_runner_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def step_security_harden_runner_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def step_security_harden_runner_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def step_security_harden_runner_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_step_security_harden_runner_available",
    "step_security_harden_runner_get_info",
    "step_security_harden_runner_memory_add",
    "step_security_harden_runner_memory_search",
    "step_security_harden_runner_run",
]
