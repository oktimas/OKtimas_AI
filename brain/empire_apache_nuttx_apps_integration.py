"""Apache NuttX Apps integration for OKTIMAS (7555/550) — os-kernel.

Upstream : https://github.com/apache/nuttx-apps
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | kernel_plan | iso_plan | syscall_plan | boot_budget

What OKTIMAS does with it: Apache NuttX Apps (apache) — kernel feature plan and boot/budget checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7555, 'slug': 'apache/nuttx-apps', 'name': 'Apache NuttX Apps', 'license': 'Apache-2.0', 'domain': 'os-kernel', 'summary': 'Apache NuttX Apps (apache) — kernel feature plan and boot/budget checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_apache_nuttx_apps_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def apache_nuttx_apps_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def apache_nuttx_apps_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def apache_nuttx_apps_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def apache_nuttx_apps_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_apache_nuttx_apps_available",
    "apache_nuttx_apps_get_info",
    "apache_nuttx_apps_memory_add",
    "apache_nuttx_apps_memory_search",
    "apache_nuttx_apps_run",
]
