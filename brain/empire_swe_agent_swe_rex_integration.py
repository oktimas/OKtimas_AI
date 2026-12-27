"""SWE-ReX integration for OKTIMAS (1149/550) — sandbox-runtime.

Upstream : https://github.com/SWE-agent/SWE-ReX
License  : MIT
Tier     : native-offline
Ops      : demo | sandbox_plan | exec_plan | isolation_check | mount_policy | egress_policy

What OKTIMAS does with it: Remote execution runtime for software-engineering agents: runs commands in a container or remote machine and streams structured output back.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1149, 'slug': 'SWE-agent/SWE-ReX', 'name': 'SWE-ReX', 'license': 'MIT', 'domain': 'sandbox-runtime', 'summary': 'Remote execution runtime for software-engineering agents: runs commands in a container or remote machine and streams structured output back.', 'extra_ops': ['sandbox_plan', 'exec_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.txt)'}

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


def is_swe_agent_swe_rex_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def swe_agent_swe_rex_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def swe_agent_swe_rex_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def swe_agent_swe_rex_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def swe_agent_swe_rex_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_swe_agent_swe_rex_available",
    "swe_agent_swe_rex_get_info",
    "swe_agent_swe_rex_memory_add",
    "swe_agent_swe_rex_memory_search",
    "swe_agent_swe_rex_run",
]
