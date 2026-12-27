"""react-native-vision-camera integration for OKTIMAS (6559/550) — mobile-framework.

Upstream : https://github.com/margelo/react-native-vision-camera
License  : MIT
Tier     : native-offline
Ops      : demo | mobileapp_plan | platform_check | mobileapp_budget

What OKTIMAS does with it: react-native-vision-camera (margelo) — app plan, platform check and build/asset budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6559, 'slug': 'margelo/react-native-vision-camera', 'name': 'react-native-vision-camera', 'license': 'MIT', 'domain': 'mobile-framework', 'summary': 'react-native-vision-camera (margelo) — app plan, platform check and build/asset budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_margelo_react_native_vision_camera_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def margelo_react_native_vision_camera_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def margelo_react_native_vision_camera_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def margelo_react_native_vision_camera_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def margelo_react_native_vision_camera_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_margelo_react_native_vision_camera_available",
    "margelo_react_native_vision_camera_get_info",
    "margelo_react_native_vision_camera_memory_add",
    "margelo_react_native_vision_camera_memory_search",
    "margelo_react_native_vision_camera_run",
]
