"""actionlint integration for OKTIMAS (774/550) — code-quality.

Upstream : https://github.com/rhysd/actionlint
License  : MIT
Tier     : native-offline
Ops      : demo | workflow_plan | lint_plan | format_plan | complexity | dead_code | sast_scan | rule_map | type_review | taint_plan | import_order | prose_lint | spell_scan

What OKTIMAS does with it: Static checker for GitHub Actions workflow files.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 774, 'slug': 'rhysd/actionlint', 'name': 'actionlint', 'license': 'MIT', 'domain': 'code-quality', 'summary': 'Static checker for GitHub Actions workflow files.', 'extra_ops': ['workflow_plan', 'lint_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.txt)'}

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


def is_rhysd_actionlint_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def rhysd_actionlint_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def rhysd_actionlint_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def rhysd_actionlint_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def rhysd_actionlint_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_rhysd_actionlint_available",
    "rhysd_actionlint_get_info",
    "rhysd_actionlint_memory_add",
    "rhysd_actionlint_memory_search",
    "rhysd_actionlint_run",
]
