"""GoRules Zen Engine integration for OKTIMAS (1162/550) — rule-engine.

Upstream : https://github.com/gorules/zen
License  : MIT
Tier     : native-offline
Ops      : demo | decision_table | rule_match | cel_expr | policy_matrix

What OKTIMAS does with it: JSON decision engine: decision tables, expression nodes and graphs evaluated deterministically over a fact object.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1162, 'slug': 'gorules/zen', 'name': 'GoRules Zen Engine', 'license': 'MIT', 'domain': 'rule-engine', 'summary': 'JSON decision engine: decision tables, expression nodes and graphs evaluated deterministically over a fact object.', 'extra_ops': ['decision_table', 'rule_match'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_gorules_zen_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def gorules_zen_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def gorules_zen_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def gorules_zen_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def gorules_zen_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_gorules_zen_available",
    "gorules_zen_get_info",
    "gorules_zen_memory_add",
    "gorules_zen_memory_search",
    "gorules_zen_run",
]
