"""ruff integration for OKTIMAS (4544/550) — code-quality.

Upstream : https://github.com/astral-sh/ruff
License  : MIT
Tier     : native-offline
Ops      : demo | lint_plan | format_plan | complexity | dead_code | sast_scan | rule_map | type_review | taint_plan | import_order | prose_lint | spell_scan

What OKTIMAS does with it: ruff (astral-sh) — lint/type plans, rule-config checks and CI time budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4544, 'slug': 'astral-sh/ruff', 'name': 'ruff', 'license': 'MIT', 'domain': 'code-quality', 'summary': 'ruff (astral-sh) — lint/type plans, rule-config checks and CI time budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_astral_sh_ruff_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def astral_sh_ruff_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def astral_sh_ruff_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def astral_sh_ruff_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def astral_sh_ruff_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_astral_sh_ruff_available",
    "astral_sh_ruff_get_info",
    "astral_sh_ruff_memory_add",
    "astral_sh_ruff_memory_search",
    "astral_sh_ruff_run",
]
