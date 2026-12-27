"""DOMjudge integration for OKTIMAS (1379/550) — assessment-tool.

Upstream : https://github.com/DOMjudge/domjudge
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | contest_policy | testcase_plan | grader_plan | rubric_plan

What OKTIMAS does with it: Programming contest judge with sandboxed submissions and live scoreboard.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1379, 'slug': 'DOMjudge/domjudge', 'name': 'DOMjudge', 'license': 'GPL-2.0', 'domain': 'assessment-tool', 'summary': 'Programming contest judge with sandboxed submissions and live scoreboard.', 'extra_ops': ['contest_policy', 'testcase_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from COPYING)'}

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


def is_domjudge_domjudge_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def domjudge_domjudge_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def domjudge_domjudge_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def domjudge_domjudge_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def domjudge_domjudge_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_domjudge_domjudge_available",
    "domjudge_domjudge_get_info",
    "domjudge_domjudge_memory_add",
    "domjudge_domjudge_memory_search",
    "domjudge_domjudge_run",
]
