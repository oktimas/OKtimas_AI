"""stable-diffusion-webui integration for OKTIMAS (6107/550) — vision-models.

Upstream : https://github.com/AUTOMATIC1111/stable-diffusion-webui
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | detection_plan | segmentation_plan | pose_plan | ocr_plan | augmentation_plan

What OKTIMAS does with it: Stable-diffusion-webui (AUTOMATIC1111) — generative-media plans, model checks and render budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6107, 'slug': 'AUTOMATIC1111/stable-diffusion-webui', 'name': 'stable-diffusion-webui', 'license': 'AGPL-3.0', 'domain': 'vision-models', 'summary': 'Stable-diffusion-webui (AUTOMATIC1111) — generative-media plans, model checks and render budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE.txt)'}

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


def is_automatic1111_stable_diffusion_webui_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def automatic1111_stable_diffusion_webui_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def automatic1111_stable_diffusion_webui_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def automatic1111_stable_diffusion_webui_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def automatic1111_stable_diffusion_webui_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_automatic1111_stable_diffusion_webui_available",
    "automatic1111_stable_diffusion_webui_get_info",
    "automatic1111_stable_diffusion_webui_memory_add",
    "automatic1111_stable_diffusion_webui_memory_search",
    "automatic1111_stable_diffusion_webui_run",
]
