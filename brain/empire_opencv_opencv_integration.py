"""OpenCV integration for OKTIMAS (1420/550) — vision-models.

Upstream : https://github.com/opencv/opencv
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | detection_plan | augmentation_plan | segmentation_plan | pose_plan | ocr_plan

What OKTIMAS does with it: Classical computer-vision library: filtering, features, geometry.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1420, 'slug': 'opencv/opencv', 'name': 'OpenCV', 'license': 'Apache-2.0', 'domain': 'vision-models', 'summary': 'Classical computer-vision library: filtering, features, geometry.', 'extra_ops': ['detection_plan', 'augmentation_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_opencv_opencv_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def opencv_opencv_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def opencv_opencv_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def opencv_opencv_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def opencv_opencv_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_opencv_opencv_available",
    "opencv_opencv_get_info",
    "opencv_opencv_memory_add",
    "opencv_opencv_memory_search",
    "opencv_opencv_run",
]
