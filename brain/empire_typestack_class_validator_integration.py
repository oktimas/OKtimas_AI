"""class-validator integration for OKTIMAS (4142/550) — data-validation.

Upstream : https://github.com/typestack/class-validator
License  : MIT
Tier     : native-offline
Ops      : demo | schema_check | coerce_plan | quality_rules | type_map

What OKTIMAS does with it: Class-validator (typestack) — schema checks, coercion plans and quality rules.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4142, 'slug': 'typestack/class-validator', 'name': 'class-validator', 'license': 'MIT', 'domain': 'data-validation', 'summary': 'Class-validator (typestack) — schema checks, coercion plans and quality rules.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_typestack_class_validator_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def typestack_class_validator_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def typestack_class_validator_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def typestack_class_validator_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def typestack_class_validator_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_typestack_class_validator_available",
    "typestack_class_validator_get_info",
    "typestack_class_validator_memory_add",
    "typestack_class_validator_memory_search",
    "typestack_class_validator_run",
]
