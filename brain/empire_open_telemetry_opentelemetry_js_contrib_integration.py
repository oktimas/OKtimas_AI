"""opentelemetry-js-contrib integration for OKTIMAS (6773/550) — observability.

Upstream : https://github.com/open-telemetry/opentelemetry-js-contrib
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | check_plan | slo_plan | status_page_plan

What OKTIMAS does with it: opentelemetry-js-contrib (open-telemetry) — telemetry plan, SLO/alert check and ingest budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6773, 'slug': 'open-telemetry/opentelemetry-js-contrib', 'name': 'opentelemetry-js-contrib', 'license': 'Apache-2.0', 'domain': 'observability', 'summary': 'opentelemetry-js-contrib (open-telemetry) — telemetry plan, SLO/alert check and ingest budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_open_telemetry_opentelemetry_js_contrib_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def open_telemetry_opentelemetry_js_contrib_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def open_telemetry_opentelemetry_js_contrib_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def open_telemetry_opentelemetry_js_contrib_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def open_telemetry_opentelemetry_js_contrib_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_open_telemetry_opentelemetry_js_contrib_available",
    "open_telemetry_opentelemetry_js_contrib_get_info",
    "open_telemetry_opentelemetry_js_contrib_memory_add",
    "open_telemetry_opentelemetry_js_contrib_memory_search",
    "open_telemetry_opentelemetry_js_contrib_run",
]
