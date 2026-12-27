"""Anything2Explainer integration for OKTIMAS (2908/550) — video.

Upstream : https://github.com/Vincentwei1021/anything2explainer
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | transcode_plan | scene_split | render_plan

What OKTIMAS does with it: Agent skill that turns any topic into a narrated motion-graphics explainer video with subtitles.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2908, 'slug': 'Vincentwei1021/anything2explainer', 'name': 'Anything2Explainer', 'license': 'NOASSERTION', 'domain': 'video', 'summary': 'Agent skill that turns any topic into a narrated motion-graphics explainer video with subtitles.', 'extra_ops': ['transcode_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_vincentwei1021_anything2explainer_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vincentwei1021_anything2explainer_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vincentwei1021_anything2explainer_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vincentwei1021_anything2explainer_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vincentwei1021_anything2explainer_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vincentwei1021_anything2explainer_available",
    "vincentwei1021_anything2explainer_get_info",
    "vincentwei1021_anything2explainer_memory_add",
    "vincentwei1021_anything2explainer_memory_search",
    "vincentwei1021_anything2explainer_run",
]
