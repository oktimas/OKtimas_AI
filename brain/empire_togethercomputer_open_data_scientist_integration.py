"""Open Data Scientist integration for OKTIMAS (6252/550) — data-synthesis.

Upstream : https://github.com/togethercomputer/open-data-scientist
License  : MIT
Tier     : native-offline
Ops      : demo | dataset_audit | filter | synthesize | dedup

What OKTIMAS does with it: Open AI data scientist agent that automates complex data analysis tasks using the ReAct framework. Execute Python code locally or in the cloud, upload datasets, and generate detailed analytical reports with minimal setup.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6252, 'slug': 'togethercomputer/open-data-scientist', 'name': 'Open Data Scientist', 'license': 'MIT', 'domain': 'data-synthesis', 'summary': 'Open AI data scientist agent that automates complex data analysis tasks using the ReAct framework. Execute Python code locally or in the cloud, upload datasets, and generate detailed analytical reports with minimal setup.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_togethercomputer_open_data_scientist_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def togethercomputer_open_data_scientist_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def togethercomputer_open_data_scientist_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def togethercomputer_open_data_scientist_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def togethercomputer_open_data_scientist_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_togethercomputer_open_data_scientist_available",
    "togethercomputer_open_data_scientist_get_info",
    "togethercomputer_open_data_scientist_memory_add",
    "togethercomputer_open_data_scientist_memory_search",
    "togethercomputer_open_data_scientist_run",
]
