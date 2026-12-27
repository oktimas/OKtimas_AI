"""Nilearn — neuroimaging ML, native OKTIMAS integration (repo #62).

Upstream: https://github.com/nilearn/nilearn
License: **BSD-3-Clause** (verified via GitHub API 2026-12-07). Source is NOT
vendored; installed package ``nilearn==0.14.1`` is wrapped.

Ops (offline, real maths on caller arrays)
    describe_image(data)                4-D fMRI shape/affine summary
    mask_signals(data, mask=None)       NiftiMasker extraction -> time x voxels

Safety
    * Fully offline; nothing written to disk.
    * Data caps: <= 200,000 voxels, <= 2,000 time points.
    * Errors -> ``{"ok": False, "error": ...}``; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Dict, Optional

REPO = "https://github.com/nilearn/nilearn"
PACKAGE = "nilearn"
PINNED_VERSION = "0.14.1"
LICENSE = "BSD-3-Clause"
LICENSE_VERIFIED = "GitHub API license.spdx_id == BSD-3-Clause (2026-12-07)"
MAX_VOXELS = 200_000
MAX_TIMEPOINTS = 2_000

try:  # optional dependency
    import nilearn  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("nilearn")
    except Exception:
        INSTALLED_VERSION = getattr(nilearn, "__version__", "unknown")
except BaseException as exc:  # pragma: no cover
    nilearn = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 120) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _array(data: Any) -> Any:
    import numpy as np  # type: ignore

    array = np.asarray(data, dtype=float)
    if array.ndim != 4:
        raise ValueError("data must be 4-D (x, y, z, time)")
    x, y, z, t = array.shape
    if x * y * z > MAX_VOXELS:
        raise ValueError(f"too many voxels (> {MAX_VOXELS})")
    if t > MAX_TIMEPOINTS or t < 1:
        raise ValueError(f"time points must be within 1..{MAX_TIMEPOINTS}")
    if not np.isfinite(array).all():
        raise ValueError("data contains NaN/inf")
    return array


def describe_image(data: Any) -> Dict[str, Any]:
    """Describe a 4-D fMRI array (offline)."""
    try:
        array = _array(data)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "shape": list(array.shape),
            "voxels": int(array.shape[0] * array.shape[1] * array.shape[2]),
            "timepoints": int(array.shape[3]),
            "mean": round(float(array.mean()), 6),
            "std": round(float(array.std()), 6)}


def mask_signals(data: Any, mask: Any = None) -> Dict[str, Any]:
    """Extract masked voxel time series with Nilearn's NiftiMasker (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"nilearn not installed ({LOAD_ERROR})"}
    try:
        import numpy as np  # type: ignore
        import nibabel as nib  # type: ignore
        from nilearn.maskers import NiftiMasker  # type: ignore

        array = _array(data)
        affine = np.eye(4)
        img = nib.Nifti1Image(array, affine=affine)
        if mask is None:
            # Deterministic whole-brain mask (mask_strategy="background" fails on
            # homogeneous synthetic data, so we never rely on it).
            mask_img = nib.Nifti1Image(np.ones(array.shape[:3], dtype="uint8"),
                                       affine=affine)
            masker = NiftiMasker(mask_img=mask_img)
        else:
            mask_array = np.asarray(mask)
            if mask_array.ndim != 3:
                return {"ok": False, "error": "mask must be 3-D (x, y, z)"}
            if mask_array.shape != array.shape[:3]:
                return {"ok": False, "error": "mask shape must match data x,y,z"}
            mask_img = nib.Nifti1Image((mask_array > 0).astype("uint8"), affine=affine)
            masker = NiftiMasker(mask_img=mask_img)
        signals = masker.fit_transform(img)
        preview = None
        if getattr(signals, "shape", (0,))[0]:
            preview = [round(float(v), 4) for v in signals[0][:8]]
        return {"ok": True, "timepoints": int(signals.shape[0]),
                "voxels": int(signals.shape[1]),
                "mean_signal": round(float(signals.mean()), 6),
                "first_timepoint_preview": preview}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def info() -> Dict[str, Any]:
    return {
        "number": 62,
        "name": "Nilearn",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "offline": True,
        "ops": ["describe_image", "mask_signals", "info"],
        "native_tools": ["nilearn_describe", "nilearn_mask", "nilearn_info"],
        "limits": {"max_voxels": MAX_VOXELS, "max_timepoints": MAX_TIMEPOINTS},
    }


def tool_describe(data: Any) -> Dict[str, Any]:
    return describe_image(data)


def tool_mask(data: Any, mask: Any = None) -> Dict[str, Any]:
    return mask_signals(data, mask)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "describe_image", "mask_signals", "info",
           "tool_describe", "tool_mask", "tool_info"]
