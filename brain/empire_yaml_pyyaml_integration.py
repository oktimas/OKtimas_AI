"""PyYAML integration for OKTIMAS (1548/550) — config-format.

Upstream : https://github.com/yaml/pyyaml
License  : MIT
Tier     : native-offline
Ops      : demo | yaml_risk_check | config_validate | schema_diff_plan

What OKTIMAS does with it: YAML parser and emitter for Python with safe loaders.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1548, 'slug': 'yaml/pyyaml', 'name': 'PyYAML', 'license': 'MIT', 'domain': 'config-format', 'summary': 'YAML parser and emitter for Python with safe loaders.', 'extra_ops': ['yaml_risk_check', 'config_validate'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_yaml_pyyaml_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yaml_pyyaml_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yaml_pyyaml_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yaml_pyyaml_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yaml_pyyaml_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yaml_pyyaml_available",
    "yaml_pyyaml_get_info",
    "yaml_pyyaml_memory_add",
    "yaml_pyyaml_memory_search",
    "yaml_pyyaml_run",
]
