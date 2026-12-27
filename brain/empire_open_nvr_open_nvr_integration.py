"""Open Nvr integration for OKTIMAS (5557/550) — rl-environment.

Upstream : https://github.com/open-nvr/open-nvr
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Open vision AI platform for the cameras you already have. Records like an NVR, runs any AI model through one open contract, and ships apps: plates, PPE, intrusion, search by description, a camera agent, a ROS 2 bridge for robots.…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5557, 'slug': 'open-nvr/open-nvr', 'name': 'Open Nvr', 'license': 'AGPL-3.0', 'domain': 'rl-environment', 'summary': 'Open vision AI platform for the cameras you already have. Records like an NVR, runs any AI model through one open contract, and ships apps: plates, PPE, intrusion, search by description, a camera agent, a ROS 2 bridge for robots.…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_open_nvr_open_nvr_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def open_nvr_open_nvr_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def open_nvr_open_nvr_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def open_nvr_open_nvr_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def open_nvr_open_nvr_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_open_nvr_open_nvr_available",
    "open_nvr_open_nvr_get_info",
    "open_nvr_open_nvr_memory_add",
    "open_nvr_open_nvr_memory_search",
    "open_nvr_open_nvr_run",
]
