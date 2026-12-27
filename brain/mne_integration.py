"""MNE-Python — EEG/MEG analysis, native OKTIMAS integration (repo #61).

Upstream: https://github.com/mne-tools/mne-python
License: **BSD-3-Clause** (verified via GitHub API 2026-12-07). Source is NOT
vendored; installed package ``mne==1.13.2`` is wrapped.

Ops (offline, real maths on caller data)
    describe_raw(raw)                   channels / sampling / duration
    make_raw(data, sfreq, channels)     build an MNE RawArray from arrays
    filter_raw(raw, l_freq, h_freq)     zero-phase band-pass (FIR)
    psd_summary(raw, fmin, fmax)        Welch PSD peak + power per channel

Safety
    * Fully offline; no data is written to disk.
    * Array sizes are capped (channels <= 64, samples <= 200,000).
    * Errors -> ``{"ok": False, "error": ...}``; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

REPO = "https://github.com/mne-tools/mne-python"
PACKAGE = "mne"
PINNED_VERSION = "1.13.2"
LICENSE = "BSD-3-Clause"
LICENSE_VERIFIED = "GitHub API license.spdx_id == BSD-3-Clause (2026-12-07)"
MAX_CHANNELS = 64
MAX_SAMPLES = 200_000

try:  # optional dependency
    import mne  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("mne")
    except Exception:
        INSTALLED_VERSION = getattr(mne, "__version__", "unknown")
except BaseException as exc:  # pragma: no cover
    mne = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 120) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def describe_raw(raw: Any) -> Dict[str, Any]:
    """Describe an MNE Raw object (offline)."""
    if raw is None:
        return {"ok": False, "error": "raw is required"}
    try:
        sfreq = float(raw.info["sfreq"])
        n_times = int(raw.n_times)
        return {
            "ok": True,
            "channels": int(raw.info["nchan"]),
            "ch_names": [_text(c, 60) for c in raw.ch_names[:MAX_CHANNELS]],
            "sfreq": round(sfreq, 3),
            "samples": n_times,
            "duration_s": round(n_times / sfreq, 3) if sfreq else 0.0,
        }
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def make_raw(data: Any, sfreq: Any = 250, channels: Any = None) -> Dict[str, Any]:
    """Build an MNE RawArray from numeric arrays (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"mne not installed ({LOAD_ERROR})"}
    try:
        sfreq_f = float(sfreq)
    except Exception:
        return {"ok": False, "error": "sfreq must be a number"}
    if not 1 <= sfreq_f <= 100_000:
        return {"ok": False, "error": "sfreq must be within 1..100000"}
    try:
        import numpy as np  # type: ignore

        array = np.asarray(data, dtype=float)
        if array.ndim == 1:
            array = array[np.newaxis, :]
        if array.ndim != 2:
            return {"ok": False, "error": "data must be 1-D or 2-D (channels x samples)"}
        n_channels, n_samples = array.shape
        if n_channels > MAX_CHANNELS:
            return {"ok": False, "error": f"too many channels (> {MAX_CHANNELS})"}
        if n_samples > MAX_SAMPLES:
            return {"ok": False, "error": f"too many samples (> {MAX_SAMPLES})"}
        names = list(channels or [f"EEG{i + 1:03d}" for i in range(n_channels)])
        if len(names) != n_channels:
            return {"ok": False, "error": "channels count must match data rows"}
        info_obj = mne.create_info([_text(n, 60) for n in names], sfreq_f, ch_types="eeg")
        raw = mne.io.RawArray(array, info_obj, verbose="ERROR")
        return {"ok": True, "raw": raw, **_strip(describe_raw(raw))}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def _strip(payload: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in payload.items() if k != "ok"}


def filter_raw(raw: Any, l_freq: Any = 1.0, h_freq: Any = 30.0) -> Dict[str, Any]:
    """Zero-phase FIR band-pass filter an MNE Raw in place (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"mne not installed ({LOAD_ERROR})"}
    if raw is None:
        return {"ok": False, "error": "raw is required"}
    try:
        low, high = float(l_freq), float(h_freq)
    except Exception:
        return {"ok": False, "error": "l_freq/h_freq must be numbers"}
    if low < 0 or high <= low:
        return {"ok": False, "error": "require 0 <= l_freq < h_freq"}
    try:
        raw.filter(l_freq=low, h_freq=high, verbose="ERROR")
        return {"ok": True, "l_freq": low, "h_freq": high,
                **_strip(describe_raw(raw))}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def psd_summary(raw: Any, fmin: Any = 1.0, fmax: Any = 45.0) -> Dict[str, Any]:
    """Welch PSD per channel: peak frequency and mean power (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"mne not installed ({LOAD_ERROR})"}
    if raw is None:
        return {"ok": False, "error": "raw is required"}
    try:
        low, high = float(fmin), float(fmax)
    except Exception:
        return {"ok": False, "error": "fmin/fmax must be numbers"}
    if low < 0 or high <= low:
        return {"ok": False, "error": "require 0 <= fmin < fmax"}
    try:
        spectrum = raw.compute_psd(method="welch", fmin=low, fmax=high, verbose="ERROR")
        psds = spectrum.get_data()  # channels x freqs
        freqs = spectrum.freqs
        rows: List[Dict[str, Any]] = []
        for idx, name in enumerate(spectrum.ch_names):
            values = psds[idx]
            peak_idx = int(values.argmax()) if len(values) else 0
            rows.append({
                "channel": _text(name, 60),
                "peak_freq_hz": round(float(freqs[peak_idx]), 3) if len(freqs) else None,
                "peak_power": float(f"{values[peak_idx]:.6g}") if len(values) else None,
                "mean_power": float(f"{values.mean():.6g}") if len(values) else None,
            })
        return {"ok": True, "fmin": low, "fmax": high, "channels": rows}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def info() -> Dict[str, Any]:
    return {
        "number": 61,
        "name": "MNE-Python",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "offline": True,
        "ops": ["describe_raw", "make_raw", "filter_raw", "psd_summary", "info"],
        "native_tools": ["mne_raw", "mne_filter", "mne_psd", "mne_info"],
        "limits": {"max_channels": MAX_CHANNELS, "max_samples": MAX_SAMPLES},
    }


def tool_raw(data: Any, sfreq: Any = 250) -> Dict[str, Any]:
    out = make_raw(data, sfreq)
    if out.get("ok"):
        out.pop("raw", None)
    return out


def tool_filter(data: Any, sfreq: Any = 250, l_freq: Any = 1.0,
                h_freq: Any = 30.0) -> Dict[str, Any]:
    built = make_raw(data, sfreq)
    if not built.get("ok"):
        return built
    return filter_raw(built["raw"], l_freq, h_freq)


def tool_psd(data: Any, sfreq: Any = 250, fmin: Any = 1.0,
             fmax: Any = 45.0) -> Dict[str, Any]:
    built = make_raw(data, sfreq)
    if not built.get("ok"):
        return built
    return psd_summary(built["raw"], fmin, fmax)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "describe_raw", "make_raw", "filter_raw",
           "psd_summary", "info", "tool_raw", "tool_filter", "tool_psd", "tool_info"]
