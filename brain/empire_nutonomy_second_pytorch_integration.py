"""second.pytorch integration for OKTIMAS (3178/550) — vision-models.

Upstream : https://github.com/nutonomy/second.pytorch
License  : MIT
Tier     : native-offline
Ops      : demo | detection_plan | segmentation_plan | pose_plan | ocr_plan | augmentation_plan

What OKTIMAS does with it: SECOND sparse-convolution 3D detector with the PyTorch training pipeline

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3178, 'slug': 'nutonomy/second.pytorch', 'name': 'second.pytorch', 'license': 'MIT', 'domain': 'vision-models', 'summary': 'SECOND sparse-convolution 3D detector with the PyTorch training pipeline', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_nutonomy_second_pytorch_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nutonomy_second_pytorch_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nutonomy_second_pytorch_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nutonomy_second_pytorch_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nutonomy_second_pytorch_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nutonomy_second_pytorch_available",
    "nutonomy_second_pytorch_get_info",
    "nutonomy_second_pytorch_memory_add",
    "nutonomy_second_pytorch_memory_search",
    "nutonomy_second_pytorch_run",
]
