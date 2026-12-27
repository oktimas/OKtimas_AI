"""pywinauto integration for OKTIMAS (5932/550) — desktop-automation.

Upstream : https://github.com/pywinauto/pywinauto
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | action_plan | window_map | selector_strategy | risk_check

What OKTIMAS does with it: pywinauto (pywinauto) — action plan, window/selector map and risk check before input.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5932, 'slug': 'pywinauto/pywinauto', 'name': 'pywinauto', 'license': 'BSD-3-Clause', 'domain': 'desktop-automation', 'summary': 'pywinauto (pywinauto) — action plan, window/selector map and risk check before input.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_pywinauto_pywinauto_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pywinauto_pywinauto_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pywinauto_pywinauto_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pywinauto_pywinauto_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pywinauto_pywinauto_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pywinauto_pywinauto_available",
    "pywinauto_pywinauto_get_info",
    "pywinauto_pywinauto_memory_add",
    "pywinauto_pywinauto_memory_search",
    "pywinauto_pywinauto_run",
]
