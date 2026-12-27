"""find-sec-bugs/find-sec-bugs integration for OKTIMAS (8810/550) — code-quality.

Upstream : https://github.com/find-sec-bugs/find-sec-bugs
License  : LGPL-3.0
Tier     : native-offline
Ops      : demo | lint_plan | format_plan | complexity | dead_code | sast_scan | rule_map | type_review | taint_plan | import_order | prose_lint | spell_scan

What OKTIMAS does with it: Find Security Bugs (find-sec-bugs) — static-analysis plans, rule coverage checks and finding budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8810, 'slug': 'find-sec-bugs/find-sec-bugs', 'name': 'find-sec-bugs/find-sec-bugs', 'license': 'LGPL-3.0', 'domain': 'code-quality', 'summary': 'Find Security Bugs (find-sec-bugs) — static-analysis plans, rule coverage checks and finding budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'LGPL-3.0 (read from LICENSE)'}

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


def is_find_sec_bugs_find_sec_bugs_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def find_sec_bugs_find_sec_bugs_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def find_sec_bugs_find_sec_bugs_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def find_sec_bugs_find_sec_bugs_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def find_sec_bugs_find_sec_bugs_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_find_sec_bugs_find_sec_bugs_available",
    "find_sec_bugs_find_sec_bugs_get_info",
    "find_sec_bugs_find_sec_bugs_memory_add",
    "find_sec_bugs_find_sec_bugs_memory_search",
    "find_sec_bugs_find_sec_bugs_run",
]
