"""fyne-io/demo-gallery integration for OKTIMAS (6948/550) — desktop-app.

Upstream : https://github.com/fyne-io/demo
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | desktop_plan | bundle_plan | sign_plan | runtime_budget

What OKTIMAS does with it: Demo Gallery (fyne-io) — desktop app plans, packaging checks and size budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6948, 'slug': 'fyne-io/demo', 'name': 'fyne-io/demo-gallery', 'license': 'BSD-3-Clause', 'domain': 'desktop-app', 'summary': 'Demo Gallery (fyne-io) — desktop app plans, packaging checks and size budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_fyne_io_demo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def fyne_io_demo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def fyne_io_demo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def fyne_io_demo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def fyne_io_demo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_fyne_io_demo_available",
    "fyne_io_demo_get_info",
    "fyne_io_demo_memory_add",
    "fyne_io_demo_memory_search",
    "fyne_io_demo_run",
]
