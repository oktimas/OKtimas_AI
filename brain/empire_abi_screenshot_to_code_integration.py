"""screenshot-to-code integration for OKTIMAS (9272/550) — ui-visual.

Upstream : https://github.com/abi/screenshot-to-code
License  : MIT
Tier     : native-offline
Ops      : demo | visual_plan | snapshot_policy | visual_diff_check

What OKTIMAS does with it: screenshot-to-code — screenshot/design-to-code generation: visual plan, snapshot policy and visual diff check for UI reproductions.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9272, 'slug': 'abi/screenshot-to-code', 'name': 'screenshot-to-code', 'license': 'MIT', 'domain': 'ui-visual', 'summary': 'screenshot-to-code — screenshot/design-to-code generation: visual plan, snapshot policy and visual diff check for UI reproductions.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_abi_screenshot_to_code_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def abi_screenshot_to_code_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def abi_screenshot_to_code_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def abi_screenshot_to_code_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def abi_screenshot_to_code_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_abi_screenshot_to_code_available",
    "abi_screenshot_to_code_get_info",
    "abi_screenshot_to_code_memory_add",
    "abi_screenshot_to_code_memory_search",
    "abi_screenshot_to_code_run",
]
