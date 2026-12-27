"""python-matter-server integration for OKTIMAS (6683/550) — home-automation.

Upstream : https://github.com/matter-js/python-matter-server
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | device_map | home_scene_plan | event_budget

What OKTIMAS does with it: python-matter-server (matter-js) — automation plan, device mapping check and message budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6683, 'slug': 'matter-js/python-matter-server', 'name': 'python-matter-server', 'license': 'Apache-2.0', 'domain': 'home-automation', 'summary': 'python-matter-server (matter-js) — automation plan, device mapping check and message budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_matter_js_python_matter_server_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def matter_js_python_matter_server_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def matter_js_python_matter_server_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def matter_js_python_matter_server_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def matter_js_python_matter_server_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_matter_js_python_matter_server_available",
    "matter_js_python_matter_server_get_info",
    "matter_js_python_matter_server_memory_add",
    "matter_js_python_matter_server_memory_search",
    "matter_js_python_matter_server_run",
]
