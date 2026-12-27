"""desktop integration for OKTIMAS (9263/550) — sandbox-runtime.

Upstream : https://github.com/e2b-dev/desktop
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | sandbox_plan | isolation_check | exec_plan | mount_policy | egress_policy

What OKTIMAS does with it: e2b desktop — sandboxed virtual desktop for computer-use agents: sandbox plan, isolation check and exec/mount/egress policy for untrusted GUI work.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9263, 'slug': 'e2b-dev/desktop', 'name': 'desktop', 'license': 'Apache-2.0', 'domain': 'sandbox-runtime', 'summary': 'e2b desktop — sandboxed virtual desktop for computer-use agents: sandbox plan, isolation check and exec/mount/egress policy for untrusted GUI work.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_e2b_dev_desktop_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def e2b_dev_desktop_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def e2b_dev_desktop_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def e2b_dev_desktop_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def e2b_dev_desktop_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_e2b_dev_desktop_available",
    "e2b_dev_desktop_get_info",
    "e2b_dev_desktop_memory_add",
    "e2b_dev_desktop_memory_search",
    "e2b_dev_desktop_run",
]
