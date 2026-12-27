"""EasyOCR integration for OKTIMAS (1444/550) — vision-toolkit.

Upstream : https://github.com/JaidedAI/EasyOCR
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | model_zoo_plan | tiling_plan | tracking_plan | embedding_plan | face_pipeline_plan

What OKTIMAS does with it: Multilingual OCR with a simple Python API.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1444, 'slug': 'JaidedAI/EasyOCR', 'name': 'EasyOCR', 'license': 'Apache-2.0', 'domain': 'vision-toolkit', 'summary': 'Multilingual OCR with a simple Python API.', 'extra_ops': ['model_zoo_plan', 'tiling_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_jaidedai_easyocr_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jaidedai_easyocr_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jaidedai_easyocr_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jaidedai_easyocr_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jaidedai_easyocr_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jaidedai_easyocr_available",
    "jaidedai_easyocr_get_info",
    "jaidedai_easyocr_memory_add",
    "jaidedai_easyocr_memory_search",
    "jaidedai_easyocr_run",
]
