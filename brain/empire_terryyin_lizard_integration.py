"""Lizard integration for OKTIMAS (780/550) — code-quality.

Upstream : https://github.com/terryyin/lizard
License  : MIT
Tier     : native-offline
Ops      : demo | complexity | loc_stats | lint_plan | format_plan | dead_code | sast_scan | rule_map | type_review | taint_plan | import_order | prose_lint | spell_scan

What OKTIMAS does with it: Cyclomatic complexity analyser for many languages.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 780, 'slug': 'terryyin/lizard', 'name': 'Lizard', 'license': 'MIT', 'domain': 'code-quality', 'summary': 'Cyclomatic complexity analyser for many languages.', 'extra_ops': ['complexity', 'loc_stats'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.txt)'}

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


def is_terryyin_lizard_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def terryyin_lizard_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def terryyin_lizard_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def terryyin_lizard_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def terryyin_lizard_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_terryyin_lizard_available",
    "terryyin_lizard_get_info",
    "terryyin_lizard_memory_add",
    "terryyin_lizard_memory_search",
    "terryyin_lizard_run",
]
