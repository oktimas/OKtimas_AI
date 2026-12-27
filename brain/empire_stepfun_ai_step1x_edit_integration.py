"""Step1X Edit integration for OKTIMAS (2727/550) — image.

Upstream : https://github.com/stepfun-ai/Step1X-Edit
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | image_plan | enhance_plan | augment_plan

What OKTIMAS does with it: Step1X-Edit instruction-based image editing model.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2727, 'slug': 'stepfun-ai/Step1X-Edit', 'name': 'Step1X Edit', 'license': 'Apache-2.0', 'domain': 'image', 'summary': 'Step1X-Edit instruction-based image editing model.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_stepfun_ai_step1x_edit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def stepfun_ai_step1x_edit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def stepfun_ai_step1x_edit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def stepfun_ai_step1x_edit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def stepfun_ai_step1x_edit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_stepfun_ai_step1x_edit_available",
    "stepfun_ai_step1x_edit_get_info",
    "stepfun_ai_step1x_edit_memory_add",
    "stepfun_ai_step1x_edit_memory_search",
    "stepfun_ai_step1x_edit_run",
]
