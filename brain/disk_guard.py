"""Disk-space guard for OKTIMAS heavy work (Stage 0).

Why: on 2026-12-16 C: fell to 0.03 GB and test/write operations failed with
ENOSPC; the "15 GB" virtual drives (G/S/T/U/V/W/X/Y/Z) mount and unmount between
sessions, so they cannot hold persistent state.  This module makes the policy
explicit:

    free_gb("C:/")                     -> float
    choose_work_drive()                -> first stable drive with >= floor
    ensure_space(min_gb=2.0, path=...) -> {"ok": bool, ...}
    status()                           -> drives + verdict

Stable-drive order is D: (data/scratch) then C: (workspace); ephemeral letters
are never chosen for persistent output.  `status()` reports them as ephemeral so
the agent can tell the user why it refuses.

Registry entry: `disk_guard(action=status|ensure|drive, min_gb, path)`.
No third-party dependency.
"""
from __future__ import annotations

import os
import shutil
from typing import Any, Dict, Iterable, List

__all__ = ["free_gb", "drive_status", "choose_work_drive", "ensure_space",
           "status", "tool_disk_guard"]

STABLE_DRIVES = ("D:", "C:")
EPHEMERAL_DRIVES = ("G:", "S:", "T:", "U:", "V:", "W:", "X:", "Y:", "Z:")
DEFAULT_FLOOR_GB = 2.0


def _root(path: str) -> str:
    drive, _ = os.path.splitdrive(os.path.abspath(path))
    return (drive + os.sep) if drive else os.path.abspath(path)


def free_gb(path: str = "C:/") -> float:
    try:
        return round(shutil.disk_usage(_root(path)).free / (1024 ** 3), 2)
    except Exception:
        return 0.0


def drive_status(drive: str) -> Dict[str, Any]:
    root = drive if drive.endswith(os.sep) else drive + os.sep
    exists = os.path.exists(root)
    return {"drive": drive, "exists": exists, "root": root,
            "free_gb": free_gb(root) if exists else 0.0,
            "kind": "stable" if drive.upper() in STABLE_DRIVES else
                    ("ephemeral" if drive.upper() in EPHEMERAL_DRIVES else "other")}


def choose_work_drive(preferred: Iterable[str] = STABLE_DRIVES,
                      min_gb: float = DEFAULT_FLOOR_GB) -> Dict[str, Any]:
    """Pick the first stable drive with enough free space (largest wins on tie)."""
    candidates: List[Dict[str, Any]] = []
    for drive in preferred:
        row = drive_status(drive)
        if row["exists"] and row["free_gb"] >= min_gb:
            candidates.append(row)
    if not candidates:
        return {"ok": False, "error": "no stable drive has %.1f GB free" % min_gb,
                "checked": [drive_status(d) for d in preferred]}
    best = max(candidates, key=lambda r: r["free_gb"])
    return {"ok": True, "drive": best["drive"], "root": best["root"],
            "free_gb": best["free_gb"], "work_dir": best["root"] + "oktimas_work"}


def ensure_space(min_gb: float = DEFAULT_FLOOR_GB, path: str = "C:/") -> Dict[str, Any]:
    free = free_gb(path)
    ok = free >= float(min_gb)
    return {"ok": ok, "path": path, "free_gb": free, "required_gb": float(min_gb),
            "reason": "" if ok else "free space %.2f GB is below the %.2f GB floor"
                                    % (free, float(min_gb))}


def status(min_gb: float = DEFAULT_FLOOR_GB) -> Dict[str, Any]:
    drives = [drive_status(d) for d in ("C:", "D:") + EPHEMERAL_DRIVES]
    present = [d for d in drives if d["exists"]]
    return {"ok": True, "floor_gb": float(min_gb), "drives": drives,
            "present": present,
            "work_drive": choose_work_drive(min_gb=min_gb),
            "ephemeral_warning": ("G/S/T/U/V/W/X/Y/Z mount and unmount between "
                                  "sessions — never store persistent state there"),
            "workspace_safe": ensure_space(min_gb, "C:/")}


def tool_disk_guard(action: str = "status", min_gb: float = DEFAULT_FLOOR_GB,
                    path: str = "C:/") -> Dict[str, Any]:
    """Registry entry: status | ensure | drive."""
    act = str(action or "status").strip().lower()
    if act == "status":
        return status(min_gb)
    if act == "ensure":
        return {"ok": True, **ensure_space(min_gb, path)}
    if act == "drive":
        return {"ok": True, **choose_work_drive(min_gb=min_gb)}
    return {"ok": False, "error": "action: status | ensure | drive"}
