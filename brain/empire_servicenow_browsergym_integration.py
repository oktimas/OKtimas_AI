"""BrowserGym integration for OKTIMAS (9279/550) — benchmark.

Upstream : https://github.com/ServiceNow/BrowserGym
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: BrowserGym — web-agent gym and benchmark environment: deterministic grading, report roll-up, needle retrieval and score normalization.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9279, 'slug': 'ServiceNow/BrowserGym', 'name': 'BrowserGym', 'license': 'Apache-2.0', 'domain': 'benchmark', 'summary': 'BrowserGym — web-agent gym and benchmark environment: deterministic grading, report roll-up, needle retrieval and score normalization.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_servicenow_browsergym_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def servicenow_browsergym_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def servicenow_browsergym_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def servicenow_browsergym_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def servicenow_browsergym_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_servicenow_browsergym_available",
    "servicenow_browsergym_get_info",
    "servicenow_browsergym_memory_add",
    "servicenow_browsergym_memory_search",
    "servicenow_browsergym_run",
]
