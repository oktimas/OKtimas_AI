"""LLM Sandbox integration for OKTIMAS (1150/550) — sandbox-runtime.

Upstream : https://github.com/vndee/llm-sandbox
License  : MIT
Tier     : native-offline
Ops      : demo | sandbox_plan | isolation_check | exec_plan | mount_policy | egress_policy

What OKTIMAS does with it: Multi-language sandbox for LLM-generated code with per-language session state and library installation inside the sandbox.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1150, 'slug': 'vndee/llm-sandbox', 'name': 'LLM Sandbox', 'license': 'MIT', 'domain': 'sandbox-runtime', 'summary': 'Multi-language sandbox for LLM-generated code with per-language session state and library installation inside the sandbox.', 'extra_ops': ['sandbox_plan', 'isolation_check'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_vndee_llm_sandbox_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vndee_llm_sandbox_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vndee_llm_sandbox_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vndee_llm_sandbox_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vndee_llm_sandbox_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vndee_llm_sandbox_available",
    "vndee_llm_sandbox_get_info",
    "vndee_llm_sandbox_memory_add",
    "vndee_llm_sandbox_memory_search",
    "vndee_llm_sandbox_run",
]
