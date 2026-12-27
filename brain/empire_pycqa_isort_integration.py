"""isort integration for OKTIMAS (764/550) — code-quality.

Upstream : https://github.com/PyCQA/isort
License  : MIT
Tier     : native-offline
Ops      : demo | import_order | lint_plan | format_plan | complexity | dead_code | sast_scan | rule_map | type_review | taint_plan | prose_lint | spell_scan

What OKTIMAS does with it: Sorts Python imports into reproducible groups.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 764, 'slug': 'PyCQA/isort', 'name': 'isort', 'license': 'MIT', 'domain': 'code-quality', 'summary': 'Sorts Python imports into reproducible groups.', 'extra_ops': ['import_order'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_pycqa_isort_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pycqa_isort_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pycqa_isort_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pycqa_isort_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pycqa_isort_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pycqa_isort_available",
    "pycqa_isort_get_info",
    "pycqa_isort_memory_add",
    "pycqa_isort_memory_search",
    "pycqa_isort_run",
]
