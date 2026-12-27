"""Flask Talisman integration for OKTIMAS (7107/550) — web-framework.

Upstream : https://github.com/GoogleCloudPlatform/flask-talisman
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | web_plan | route_check | web_budget

What OKTIMAS does with it: Flask Talisman (GoogleCloudPlatform) — framework plan, routing/middleware review and deployment notes.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7107, 'slug': 'GoogleCloudPlatform/flask-talisman', 'name': 'Flask Talisman', 'license': 'Apache-2.0', 'domain': 'web-framework', 'summary': 'Flask Talisman (GoogleCloudPlatform) — framework plan, routing/middleware review and deployment notes.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_googlecloudplatform_flask_talisman_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def googlecloudplatform_flask_talisman_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def googlecloudplatform_flask_talisman_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def googlecloudplatform_flask_talisman_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def googlecloudplatform_flask_talisman_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_googlecloudplatform_flask_talisman_available",
    "googlecloudplatform_flask_talisman_get_info",
    "googlecloudplatform_flask_talisman_memory_add",
    "googlecloudplatform_flask_talisman_memory_search",
    "googlecloudplatform_flask_talisman_run",
]
