"""Evolution Kernel integration for OKTIMAS (5563/550) — self-improvement.

Upstream : https://github.com/Protocol-zero-0/evolution-kernel
License  : MIT
Tier     : native-offline
Ops      : demo | islands | mutations | fitness_gate | score | compress

What OKTIMAS does with it: Self-improving code for any git repo: give it a measurable goal, a coding agent (Claude Code or Aider) proposes changes, the kernel scores them, keeps winners and rolls back failures. Open-source AlphaEvolve / FunSearch-style evolution…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5563, 'slug': 'Protocol-zero-0/evolution-kernel', 'name': 'Evolution Kernel', 'license': 'MIT', 'domain': 'self-improvement', 'summary': 'Self-improving code for any git repo: give it a measurable goal, a coding agent (Claude Code or Aider) proposes changes, the kernel scores them, keeps winners and rolls back failures. Open-source AlphaEvolve / FunSearch-style evolution…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_protocol_zero_0_evolution_kernel_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def protocol_zero_0_evolution_kernel_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def protocol_zero_0_evolution_kernel_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def protocol_zero_0_evolution_kernel_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def protocol_zero_0_evolution_kernel_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_protocol_zero_0_evolution_kernel_available",
    "protocol_zero_0_evolution_kernel_get_info",
    "protocol_zero_0_evolution_kernel_memory_add",
    "protocol_zero_0_evolution_kernel_memory_search",
    "protocol_zero_0_evolution_kernel_run",
]
