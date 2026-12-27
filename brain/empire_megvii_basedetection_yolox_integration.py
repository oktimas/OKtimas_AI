"""YOLOX integration for OKTIMAS (1448/550) — vision-toolkit.

Upstream : https://github.com/Megvii-BaseDetection/YOLOX
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | model_zoo_plan | tracking_plan | embedding_plan | face_pipeline_plan | tiling_plan

What OKTIMAS does with it: Anchor-free YOLO variant with strong small-model accuracy.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1448, 'slug': 'Megvii-BaseDetection/YOLOX', 'name': 'YOLOX', 'license': 'Apache-2.0', 'domain': 'vision-toolkit', 'summary': 'Anchor-free YOLO variant with strong small-model accuracy.', 'extra_ops': ['model_zoo_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_megvii_basedetection_yolox_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def megvii_basedetection_yolox_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def megvii_basedetection_yolox_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def megvii_basedetection_yolox_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def megvii_basedetection_yolox_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_megvii_basedetection_yolox_available",
    "megvii_basedetection_yolox_get_info",
    "megvii_basedetection_yolox_memory_add",
    "megvii_basedetection_yolox_memory_search",
    "megvii_basedetection_yolox_run",
]
