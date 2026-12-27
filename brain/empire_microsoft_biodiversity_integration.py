"""Biodiversity integration for OKTIMAS (3250/550) — vision-models.

Upstream : https://github.com/microsoft/Biodiversity
License  : MIT
Tier     : native-offline
Ops      : demo | detection_plan | segmentation_plan | pose_plan | ocr_plan | augmentation_plan

What OKTIMAS does with it: Camera-trap image pipeline including MegaDetector animal detection

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3250, 'slug': 'microsoft/Biodiversity', 'name': 'Biodiversity', 'license': 'MIT', 'domain': 'vision-models', 'summary': 'Camera-trap image pipeline including MegaDetector animal detection', 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_microsoft_biodiversity_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def microsoft_biodiversity_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def microsoft_biodiversity_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def microsoft_biodiversity_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def microsoft_biodiversity_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_microsoft_biodiversity_available",
    "microsoft_biodiversity_get_info",
    "microsoft_biodiversity_memory_add",
    "microsoft_biodiversity_memory_search",
    "microsoft_biodiversity_run",
]
