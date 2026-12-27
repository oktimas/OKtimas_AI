"""BrainFlow — biosignal acquisition, native OKTIMAS integration (repo #63).

Upstream: https://github.com/brainflow-dev/brainflow
License: **MIT** (LICENSE text, verified 2026-12-07) with an additional notice:
BrainFlow bundles SimpleBLE, which must not be extracted/modified. Using the
installed package as-is is fine; OKTIMAS never extracts SimpleBLE.

Ops (offline, real data path)
    describe_board(board_id)         sampling rate + EEG channel map
    synthetic_capture(seconds)       real synthetic-board session -> data summary

Safety
    * Headers are optional: no physical hardware, no network.
    * Sessions are always stopped and released in a finally block.
    * Duration capped at 3 s; data summarised (no raw dump).
    * Errors -> ``{"ok": False, "error": ...}``; never raises into the loop.
"""

from __future__ import annotations

import re
import time
from typing import Any, Dict, Optional

REPO = "https://github.com/brainflow-dev/brainflow"
PACKAGE = "brainflow"
PINNED_VERSION = "5.24.0"
LICENSE = "MIT (+ SimpleBLE notice)"
LICENSE_VERIFIED = "LICENSE text = MIT; SimpleBLE must not be extracted/modified"
MAX_SECONDS = 3.0

try:  # optional dependency
    import brainflow  # type: ignore
    from brainflow.board_shim import BoardIds, BoardShim, BrainFlowInputParams  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("brainflow")
    except Exception:
        INSTALLED_VERSION = getattr(brainflow, "__version__", "unknown")
except BaseException as exc:  # pragma: no cover
    BoardIds = BoardShim = BrainFlowInputParams = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 80) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]



def _board_name(bid: Any) -> str:
    try:
        descr = BoardShim.get_board_descr(bid)
        if isinstance(descr, dict):
            return _text(descr.get("name") or "board", 60)
    except Exception:
        pass
    return "board"


def _board_id(name: str, board_id: Any = None) -> Any:
    if board_id is not None:
        return int(board_id)
    text = _text(name, 40).lower() or "synthetic"
    mapping = {
        "synthetic": getattr(BoardIds, "SYNTHETIC_BOARD", -1),
        "cyton": getattr(BoardIds, "CYTON_BOARD", 0),
        "cyton_daisy": getattr(BoardIds, "CYTON_DAISY_BOARD", -1),
        "ganglion": getattr(BoardIds, "GANGLION_BOARD", 1),
        "muse": getattr(BoardIds, "MUSE_2_BOARD", -1),
    }
    if text not in mapping:
        raise ValueError(f"unknown board: {text}")
    return mapping[text]


def describe_board(name: str = "synthetic", board_id: Any = None) -> Dict[str, Any]:
    """Describe a BrainFlow board's sampling rate and EEG channels (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"brainflow not installed ({LOAD_ERROR})"}
    try:
        bid = _board_id(name, board_id)
        eeg = list(BoardShim.get_eeg_channels(bid))
        return {
            "ok": True,
            "board_id": int(bid),
            "board": _board_name(bid),
            "sampling_rate": int(BoardShim.get_sampling_rate(bid)),
            "eeg_channels": eeg[:32],
            "eeg_channel_count": len(eeg),
            "package": _text(getattr(BoardShim, "get_package_name", lambda _b: "")(bid), 60),
        }
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def synthetic_capture(seconds: Any = 0.5, name: str = "synthetic",
                      board_id: Any = None) -> Dict[str, Any]:
    """Run a real synthetic-board session and summarise the captured data."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"brainflow not installed ({LOAD_ERROR})"}
    try:
        duration = float(seconds)
    except Exception:
        return {"ok": False, "error": "seconds must be a number"}
    if not 0.1 <= duration <= MAX_SECONDS:
        return {"ok": False, "error": f"seconds must be within 0.1..{MAX_SECONDS}"}
    board = None
    started = False
    try:
        bid = _board_id(name, board_id)
        board = BoardShim(bid, BrainFlowInputParams())
        board.prepare_session()
        board.start_stream()
        started = True
        time.sleep(duration)
        data = board.get_board_data()
        eeg_channels = list(BoardShim.get_eeg_channels(bid))
        if getattr(data, "size", 0) == 0:
            return {"ok": True, "samples": 0, "channels": len(eeg_channels),
                    "board": _board_name(bid),
                    "note": "session ran but no samples were returned"}
        channel = eeg_channels[0]
        values = data[channel]
        return {
            "ok": True,
            "board": _board_name(bid),
            "board_id": int(bid),
            "sampling_rate": int(BoardShim.get_sampling_rate(bid)),
            "channels": len(eeg_channels),
            "samples": int(data.shape[1]),
            "seconds": duration,
            "first_channel_mean": round(float(values.mean()), 4),
            "first_channel_std": round(float(values.std()), 4),
        }
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    finally:
        if board is not None:
            try:
                if started:
                    board.stop_stream()
            except Exception:
                pass
            try:
                board.release_session()
            except Exception:
                pass


def info() -> Dict[str, Any]:
    return {
        "number": 63,
        "numbers": [63, 398],
        "lists": ["1189-list", "600-list"],
        "name": "BrainFlow",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "offline": True,
        "ops": ["describe_board", "synthetic_capture", "info"],
        "native_tools": ["brainflow_board", "brainflow_capture", "brainflow_info"],
        "limits": {"max_seconds": MAX_SECONDS},
        "note": "SimpleBLE bundled by upstream must not be extracted/modified",
    }


def tool_board(name: str = "synthetic", board_id: Any = None) -> Dict[str, Any]:
    return describe_board(name, board_id)


def tool_capture(seconds: Any = 0.5, name: str = "synthetic") -> Dict[str, Any]:
    return synthetic_capture(seconds, name)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "describe_board", "synthetic_capture", "info",
           "tool_board", "tool_capture", "tool_info"]
