"""json-schema-spec integration for OKTIMAS (4139/550) — data-validation.

Upstream : https://github.com/json-schema-org/json-schema-spec
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | schema_check | coerce_plan | quality_rules | type_map

What OKTIMAS does with it: Json-schema-spec (json-schema-org) — schema checks, coercion plans and quality rules.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4139, 'slug': 'json-schema-org/json-schema-spec', 'name': 'json-schema-spec', 'license': 'BSD-3-Clause', 'domain': 'data-validation', 'summary': 'Json-schema-spec (json-schema-org) — schema checks, coercion plans and quality rules.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_json_schema_org_json_schema_spec_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def json_schema_org_json_schema_spec_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def json_schema_org_json_schema_spec_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def json_schema_org_json_schema_spec_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def json_schema_org_json_schema_spec_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_json_schema_org_json_schema_spec_available",
    "json_schema_org_json_schema_spec_get_info",
    "json_schema_org_json_schema_spec_memory_add",
    "json_schema_org_json_schema_spec_memory_search",
    "json_schema_org_json_schema_spec_run",
]
