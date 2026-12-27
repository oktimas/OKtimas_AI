"""PCL integration for OKTIMAS (2092/550) — 3d-reconstruction.

Upstream : https://github.com/pointcloudlibrary/pcl
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | scene_plan | splat_budget | camera_plan

What OKTIMAS does with it: Point Cloud Library for 3D processing.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2092, 'slug': 'pointcloudlibrary/pcl', 'name': 'PCL', 'license': 'BSD-3-Clause', 'domain': '3d-reconstruction', 'summary': 'Point Cloud Library for 3D processing.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE.txt)'}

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


def is_pointcloudlibrary_pcl_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pointcloudlibrary_pcl_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pointcloudlibrary_pcl_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pointcloudlibrary_pcl_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pointcloudlibrary_pcl_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pointcloudlibrary_pcl_available",
    "pointcloudlibrary_pcl_get_info",
    "pointcloudlibrary_pcl_memory_add",
    "pointcloudlibrary_pcl_memory_search",
    "pointcloudlibrary_pcl_run",
]
