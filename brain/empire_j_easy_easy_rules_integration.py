"""Easy Rules integration for OKTIMAS (1164/550) — rule-engine.

Upstream : https://github.com/j-easy/easy-rules
License  : MIT
Tier     : native-offline
Ops      : demo | rule_match | policy_matrix | decision_table | cel_expr

What OKTIMAS does with it: Small Java rule engine: named rules with conditions and actions, plus rule-group activation policies.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1164, 'slug': 'j-easy/easy-rules', 'name': 'Easy Rules', 'license': 'MIT', 'domain': 'rule-engine', 'summary': 'Small Java rule engine: named rules with conditions and actions, plus rule-group activation policies.', 'extra_ops': ['rule_match', 'policy_matrix'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.md)'}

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


def is_j_easy_easy_rules_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def j_easy_easy_rules_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def j_easy_easy_rules_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def j_easy_easy_rules_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def j_easy_easy_rules_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_j_easy_easy_rules_available",
    "j_easy_easy_rules_get_info",
    "j_easy_easy_rules_memory_add",
    "j_easy_easy_rules_memory_search",
    "j_easy_easy_rules_run",
]
