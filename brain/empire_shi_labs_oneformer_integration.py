"""OneFormer integration for OKTIMAS (1451/550) — vision-toolkit.

Upstream : https://github.com/SHI-Labs/OneFormer
License  : MIT
Tier     : native-offline
Ops      : demo | model_zoo_plan | tracking_plan | embedding_plan | face_pipeline_plan | tiling_plan

What OKTIMAS does with it: Universal image segmentation with a single model.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1451, 'slug': 'SHI-Labs/OneFormer', 'name': 'OneFormer', 'license': 'MIT', 'domain': 'vision-toolkit', 'summary': 'Universal image segmentation with a single model.', 'extra_ops': ['model_zoo_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_shi_labs_oneformer_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def shi_labs_oneformer_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def shi_labs_oneformer_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def shi_labs_oneformer_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def shi_labs_oneformer_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_shi_labs_oneformer_available",
    "shi_labs_oneformer_get_info",
    "shi_labs_oneformer_memory_add",
    "shi_labs_oneformer_memory_search",
    "shi_labs_oneformer_run",
]
