"""Firecracker microVM integration for OKTIMAS.

Firecracker is a lightweight VMM (AWS) used to run untrusted agent code inside
short-lived microVMs. This module never launches a VM unless the Firecracker
binary is installed; without it, it degrades to a config planner so OKTIMAS can
still prepare a safe execution plan offline.

License: Apache-2.0 (compatible with OKTIMAS)
Original: https://github.com/firecracker-microvm/firecracker
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import shutil

_FIRECRACKER_BIN = shutil.which("firecracker")
_JAILER_BIN = shutil.which("jailer")
_FIRECRACKER_AVAILABLE = bool(_FIRECRACKER_BIN)

_logger = logging.getLogger("oktimas.firecracker")


def is_firecracker_available() -> bool:
    """Check if the firecracker binary is on PATH."""
    return _FIRECRACKER_AVAILABLE


def firecracker_get_info() -> dict:
    """Return Firecracker integration info."""
    return {
        "name": "Firecracker",
        "url": "https://github.com/firecracker-microvm/firecracker",
        "license": "Apache-2.0",
        "available": _FIRECRACKER_AVAILABLE,
        "binary": _FIRECRACKER_BIN or "",
        "jailer": _JAILER_BIN or "",
        "kind": "microVM sandbox",
        "capabilities": ["plan"],
        "functions": [
            "is_firecracker_available",
            "firecracker_get_info",
            "firecracker_plan",
            "firecracker_memory_add",
            "firecracker_memory_search",
        ],
    }


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def firecracker_plan(
    vcpu: int = 1,
    mem_mb: int = 256,
    kernel_image: str = "",
    rootfs: str = "",
    writable: bool = False,
    network: bool = False,
) -> dict:
    """Build a validated Firecracker launch plan (no VM is started).

    Returns the machine config, artifact integrity hashes, and the exact
    command line that a human can review before execution.
    """
    try:
        vcpu = max(1, min(32, int(vcpu)))
        mem_mb = max(64, min(16384, int(mem_mb)))
    except (TypeError, ValueError):
        vcpu, mem_mb = 1, 256

    problems: list[str] = []
    artifacts: dict[str, dict] = {}
    for label, path in (("kernel_image", kernel_image), ("rootfs", rootfs)):
        if not path:
            problems.append(f"{label} missing")
            continue
        if not os.path.exists(path):
            problems.append(f"{label} not found: {path}")
            continue
        artifacts[label] = {
            "path": os.path.abspath(path),
            "bytes": os.path.getsize(path),
            "sha256": _sha256_file(path),
        }

    config = {
        "boot-source": {"kernel_image_path": kernel_image or "<kernel>", "boot_args": "console=ttyS0 reboot=k"},
        "drives": [
            {
                "drive_id": "rootfs",
                "path_on_host": rootfs or "<rootfs>",
                "is_root_device": True,
                "is_read_only": not writable,
            }
        ],
        "machine-config": {"vcpu_count": vcpu, "mem_size_mib": mem_mb, "smt": False},
        "network-interfaces": [] if not network else [{"iface_id": "eth0", "host_dev_name": "tap-oktimas"}],
    }

    command = ""
    if _FIRECRACKER_BIN:
        command = f'"{_FIRECRACKER_BIN}" --no-api --config-file <plan.json>'
    else:
        problems.append("firecracker binary not installed; plan is offline-only")

    return {
        "ok": not problems,
        "available": _FIRECRACKER_AVAILABLE,
        "config": config,
        "artifacts": artifacts,
        "command": command,
        "problems": problems,
        "safety": "read-only rootfs by default; network disabled by default; no VM is started by this call",
    }


def firecracker_memory_add(text: str, namespace: str = "firecracker") -> str:
    """Store a sandbox note in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def firecracker_memory_search(query: str, namespace: str = "firecracker", k: int = 3) -> list:
    """Search sandbox notes via the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def firecracker_plan_json(**kwargs) -> str:
    """JSON wrapper used by the tool registry."""
    return json.dumps(firecracker_plan(**kwargs), ensure_ascii=False, indent=2)


__all__ = [
    "is_firecracker_available",
    "firecracker_get_info",
    "firecracker_plan",
    "firecracker_plan_json",
    "firecracker_memory_add",
    "firecracker_memory_search",
]

if _FIRECRACKER_AVAILABLE:
    _logger.info("Firecracker integration loaded (binary present)")
else:
    _logger.debug("firecracker not found - planner-only mode")
