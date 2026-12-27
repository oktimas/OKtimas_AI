"""Distroless integration for OKTIMAS (1159/550) — container-build.

Upstream : https://github.com/GoogleContainerTools/distroless
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | container_image_plan | image_size_budget | layer_audit | repro_build_plan

What OKTIMAS does with it: Minimal container base images that contain only the runtime and its dependencies — no shell, no package manager.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1159, 'slug': 'GoogleContainerTools/distroless', 'name': 'Distroless', 'license': 'Apache-2.0', 'domain': 'container-build', 'summary': 'Minimal container base images that contain only the runtime and its dependencies — no shell, no package manager.', 'extra_ops': ['container_image_plan', 'image_size_budget'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_googlecontainertools_distroless_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def googlecontainertools_distroless_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def googlecontainertools_distroless_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def googlecontainertools_distroless_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def googlecontainertools_distroless_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_googlecontainertools_distroless_available",
    "googlecontainertools_distroless_get_info",
    "googlecontainertools_distroless_memory_add",
    "googlecontainertools_distroless_memory_search",
    "googlecontainertools_distroless_run",
]
