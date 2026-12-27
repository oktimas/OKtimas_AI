"""StackStorm integration for OKTIMAS (1189/550) — cicd-pipeline.

Upstream : https://github.com/StackStorm/st2
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | pipeline_plan | rule_match | runner_matrix | gate_policy

What OKTIMAS does with it: Event-driven automation (IFTTT for ops): sensors, triggers, rules and actions with a workflow engine.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1189, 'slug': 'StackStorm/st2', 'name': 'StackStorm', 'license': 'Apache-2.0', 'domain': 'cicd-pipeline', 'summary': 'Event-driven automation (IFTTT for ops): sensors, triggers, rules and actions with a workflow engine.', 'extra_ops': ['pipeline_plan', 'rule_match'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_stackstorm_st2_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def stackstorm_st2_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def stackstorm_st2_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def stackstorm_st2_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def stackstorm_st2_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_stackstorm_st2_available",
    "stackstorm_st2_get_info",
    "stackstorm_st2_memory_add",
    "stackstorm_st2_memory_search",
    "stackstorm_st2_run",
]
