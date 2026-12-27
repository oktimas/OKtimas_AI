"""documentation integration for OKTIMAS (6702/550) — embedded-firmware.

Upstream : https://github.com/raspberrypi/documentation
License  : CC-BY-4.0
Tier     : native-offline
Ops      : demo | fw_board_plan | fw_firmware_check | fw_flash_budget | fw_pin_map

What OKTIMAS does with it: documentation (raspberrypi) — board/firmware plan, image check and flash/RAM budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6702, 'slug': 'raspberrypi/documentation', 'name': 'documentation', 'license': 'CC-BY-4.0', 'domain': 'embedded-firmware', 'summary': 'documentation (raspberrypi) — board/firmware plan, image check and flash/RAM budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'CC-BY-4.0 (read from LICENSE.md)'}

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


def is_raspberrypi_documentation_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def raspberrypi_documentation_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def raspberrypi_documentation_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def raspberrypi_documentation_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def raspberrypi_documentation_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_raspberrypi_documentation_available",
    "raspberrypi_documentation_get_info",
    "raspberrypi_documentation_memory_add",
    "raspberrypi_documentation_memory_search",
    "raspberrypi_documentation_run",
]
