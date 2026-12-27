"""kloppy — soccer event/tracking data, native OKTIMAS integration (repo #54).

Upstream: https://github.com/PySport/kloppy
License: **BSD-3-Clause** (verified via GitHub API 2026-12-07). Source is NOT
vendored; installed package ``kloppy==3.19.1`` is wrapped.

Ops
    dataset_summary(dataset)               compact summary (offline)
    to_records(dataset)                    dataset -> tidy records (offline)
    load_open_data(provider, match_id)     provider open data (opt-in network)
    load_local(provider, path)             local file via provider loader (offline)
    info()

Safety
    * Network opt-in per call (``allow_network=True``).
    * Local loads are size-capped and must be existing files.
    * Errors -> ``{"ok": False, "error": ...}``; never raises into the loop.
"""

from __future__ import annotations

import importlib
import re
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

REPO = "https://github.com/PySport/kloppy"
PACKAGE = "kloppy"
PINNED_VERSION = "3.19.1"
LICENSE = "BSD-3-Clause"
LICENSE_VERIFIED = "GitHub API license.spdx_id == BSD-3-Clause (2026-12-07)"
PROVIDERS = ("statsbomb", "opta", "sportec", "skillcorner", "metrica", "wyscout",
             "secondspectrum", "tracab", "hawkeye", "pff", "signality",
             "sportscode", "statsperform", "impect")
MAX_ROWS = 500
MAX_FILE_BYTES = 200_000_000

try:  # optional dependency
    import kloppy  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("kloppy")
    except Exception:
        INSTALLED_VERSION = getattr(kloppy, "__version__", "unknown")
except BaseException as exc:  # pragma: no cover
    kloppy = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _num(value: Any) -> Any:
    try:
        return float(value)
    except Exception:
        return value


def dataset_summary(dataset: Any) -> Dict[str, Any]:
    """Compact summary of a kloppy dataset (offline)."""
    if dataset is None:
        return {"ok": False, "error": "dataset is required"}
    try:
        records = list(dataset) if hasattr(dataset, "__iter__") and not isinstance(dataset, (dict, str)) else []
        metadata = getattr(dataset, "metadata", None)
        pitch = getattr(metadata, "pitch_dimensions", None)
        summary = {
            "ok": True,
            "records": len(records),
            "dataset_type": _text(getattr(metadata, "dataset_type", "") or type(dataset).__name__, 60),
            "frame_rate": _num(getattr(metadata, "frame_rate", "")),
            "orientation": _text(getattr(metadata, "orientation", ""), 60),
            "pitch_length": _num(getattr(pitch, "pitch_length", "")),
            "pitch_width": _num(getattr(pitch, "pitch_width", "")),
            "provider": _text(getattr(metadata, "provider", ""), 60),
        }
        return summary
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def to_records(dataset: Any, limit: int = MAX_ROWS) -> Dict[str, Any]:
    """Convert a kloppy dataset to tidy records (offline)."""
    if dataset is None:
        return {"ok": False, "error": "dataset is required"}
    cap = max(1, min(int(limit or MAX_ROWS), MAX_ROWS))
    try:
        frame = None
        if hasattr(dataset, "to_df"):
            frame = dataset.to_df()
        elif hasattr(dataset, "to_pandas"):
            frame = dataset.to_pandas()
        if frame is not None and hasattr(frame, "to_dict"):
            rows = frame.to_dict(orient="records")[:cap]
            return {"ok": True, "count": len(rows),
                    "rows": [{_text(k, 80): (v if isinstance(v, (int, float, bool)) or v is None
                                             else _text(v, 200)) for k, v in r.items()}
                             for r in rows if isinstance(r, dict)]}
        rows = []
        for record in (list(dataset) if hasattr(dataset, "__iter__") else [])[:cap]:
            item = {"type": type(record).__name__}
            for attr in ("timestamp", "period_id", "coordinates", "team_id", "player_id"):
                value = getattr(record, attr, None)
                if value is not None:
                    item[attr] = _text(value, 120)
            rows.append(item)
        return {"ok": True, "count": len(rows), "rows": rows, "source": "record-attrs"}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def _loader(provider: str) -> Any:
    name = _text(provider, 30).lower()
    if name not in PROVIDERS:
        raise ValueError(f"provider must be one of {PROVIDERS}")
    return importlib.import_module(f"kloppy.{name}")


def load_open_data(provider: str, match_id: Any = None, *,
                   allow_network: bool = False) -> Dict[str, Any]:
    """Load provider open data (network opt-in)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"kloppy not installed ({LOAD_ERROR})"}
    try:
        module = _loader(provider)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    fn = getattr(module, "load_open_data", None)
    if not callable(fn):
        return {"ok": False, "error": f"provider {provider} has no open-data loader"}
    if not allow_network:
        return {"ok": False, "provider": provider,
                "error": "network disabled: pass allow_network=True (user-approved) to download open data"}
    try:
        dataset = fn(match_id) if match_id not in (None, "") else fn()
        return {"ok": True, "provider": provider, **dataset_summary(dataset)}
    except Exception as exc:
        return {"ok": False, "provider": provider, "error": f"{type(exc).__name__}: {exc}"}


def load_local(provider: str, path: str, *, allow_local: bool = False) -> Dict[str, Any]:
    """Load a local provider file via kloppy's loader (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"kloppy not installed ({LOAD_ERROR})"}
    target = Path(_text(path, 1000)).expanduser()
    if not target.is_file():
        return {"ok": False, "error": f"file not found: {target}"}
    try:
        size = target.stat().st_size
    except OSError as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    if size > MAX_FILE_BYTES:
        return {"ok": False, "error": f"file too large (> {MAX_FILE_BYTES} bytes)"}
    if not allow_local:
        return {"ok": False, "error": "local load disabled: pass allow_local=True (explicit user file choice)"}
    try:
        module = _loader(provider)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    fn = getattr(module, "load", None)
    if not callable(fn):
        return {"ok": False, "error": f"provider {provider} has no local loader"}
    try:
        dataset = fn(str(target))
        return {"ok": True, "provider": provider, "path": str(target),
                "bytes": size, **dataset_summary(dataset)}
    except Exception as exc:
        return {"ok": False, "provider": provider, "error": f"{type(exc).__name__}: {exc}"}


def info() -> Dict[str, Any]:
    return {
        "number": 54,
        "name": "kloppy",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "network_policy": "open-data loaders: allow_network=True; local files: allow_local=True",
        "providers": list(PROVIDERS),
        "ops": ["dataset_summary", "to_records", "load_open_data", "load_local", "info"],
        "native_tools": ["kloppy_summary", "kloppy_records", "kloppy_open", "kloppy_info"],
    }


def tool_summary(dataset: Any) -> Dict[str, Any]:
    return dataset_summary(dataset)


def tool_records(dataset: Any, limit: int = MAX_ROWS) -> Dict[str, Any]:
    return to_records(dataset, limit)


def tool_open(provider: str, match_id: Any = None, allow_network: bool = False) -> Dict[str, Any]:
    return load_open_data(provider, match_id, allow_network=allow_network)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "PROVIDERS", "dataset_summary", "to_records",
           "load_open_data", "load_local", "info", "tool_summary",
           "tool_records", "tool_open", "tool_info"]
