"""CircuitPython integration for OKTIMAS (1723/550) — embedded-firmware.

Upstream : https://github.com/adafruit/circuitpython
License  : MIT
Tier     : native-offline
Ops      : demo | fw_board_plan | fw_firmware_check | fw_flash_budget | fw_pin_map

What OKTIMAS does with it: Adafruit's MicroPython fork for microcontrollers with board support and libraries.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1723, 'slug': 'adafruit/circuitpython', 'name': 'CircuitPython', 'license': 'MIT', 'domain': 'embedded-firmware', 'summary': "Adafruit's MicroPython fork for microcontrollers with board support and libraries.", 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_adafruit_circuitpython_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def adafruit_circuitpython_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def adafruit_circuitpython_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def adafruit_circuitpython_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def adafruit_circuitpython_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_adafruit_circuitpython_available",
    "adafruit_circuitpython_get_info",
    "adafruit_circuitpython_memory_add",
    "adafruit_circuitpython_memory_search",
    "adafruit_circuitpython_run",
]
