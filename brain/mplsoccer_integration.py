"""mplsoccer — football pitch rendering, native OKTIMAS integration (repo #53).

Upstream: https://github.com/andrewRowlinson/mplsoccer (MIT, verified 2026-12-07).
Source is NOT vendored; installed package ``mplsoccer==1.8.1`` is wrapped.

Op
    render_pitch(path, ...)   draw a football pitch (optionally with points) to a
                              NEW PNG file, offline, headless (Agg backend).

Safety
    * No network. No arbitrary code. Fixed pitch types only.
    * Output must end in .png, parent must exist, existing file is NOT overwritten
      unless ``overwrite=True``; write goes to a temp file then atomic replace.
    * Errors -> ``{"ok": False, "error": ...}``; never raises into the loop.
"""

from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO = "https://github.com/andrewRowlinson/mplsoccer"
PACKAGE = "mplsoccer"
PINNED_VERSION = "1.8.1"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-07)"
PITCH_TYPES = ("statsbomb", "opta", "tracab", "metricasports", "wyscout", "uefa")
MAX_POINTS = 500

try:  # optional dependency
    import matplotlib  # type: ignore

    matplotlib.use("Agg", force=True)
    import matplotlib.pyplot as plt  # type: ignore
    from mplsoccer import Pitch  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("mplsoccer")
    except Exception:
        INSTALLED_VERSION = "unknown"
except BaseException as exc:  # pragma: no cover
    plt = None  # type: ignore
    Pitch = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 100) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _colour(value: Any, default: str) -> str:
    text = _text(value, 20) or default
    if not re.match(r"^#[0-9A-Fa-f]{6}$|^[a-zA-Z]{3,20}$", text):
        raise ValueError(f"invalid colour: {text!r}")
    return text


def render_pitch(
    output_path: str,
    *,
    pitch_type: str = "statsbomb",
    half: bool = False,
    line_color: str = "#000000",
    pitch_color: str = "#ffffff",
    points: Optional[List[Any]] = None,
    point_color: str = "#c0392b",
    dpi: int = 100,
    overwrite: bool = False,
) -> Dict[str, Any]:
    """Render a football pitch (optionally with scatter points) to a new PNG."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"mplsoccer not installed ({LOAD_ERROR})"}
    kind = _text(pitch_type, 30).lower() or "statsbomb"
    if kind not in PITCH_TYPES:
        return {"ok": False, "error": f"pitch_type must be one of {PITCH_TYPES}"}
    output = Path(output_path).expanduser().resolve()
    if output.suffix.casefold() != ".png":
        return {"ok": False, "error": "output_path must end in .png"}
    if not output.parent.is_dir():
        return {"ok": False, "error": f"output directory does not exist: {output.parent}"}
    if output.exists() and not overwrite:
        return {"ok": False, "error": f"output already exists; refusing to overwrite: {output}"}

    clean_points: List[Any] = []
    for item in (points or [])[:MAX_POINTS]:
        if isinstance(item, (list, tuple)) and len(item) >= 2:
            try:
                clean_points.append((float(item[0]), float(item[1])))
            except Exception:
                return {"ok": False, "error": "points must be numeric (x, y) pairs"}
        else:
            return {"ok": False, "error": "points must be (x, y) pairs"}

    fig = None
    tmp_path = None
    try:
        figure_dpi = max(30, min(int(dpi or 100), 300))
        pitch = Pitch(pitch_type=kind, half=bool(half),
                      line_color=_colour(line_color, "#000000"),
                      pitch_color=_colour(pitch_color, "#ffffff"))
        fig, ax = pitch.draw(figsize=(8, 5.5))
        if clean_points:
            xs = [p[0] for p in clean_points]
            ys = [p[1] for p in clean_points]
            ax.scatter(xs, ys, s=40, color=_colour(point_color, "#c0392b"),
                       edgecolors="white", linewidths=0.5, zorder=5)
        handle = tempfile.NamedTemporaryFile(suffix=".png", delete=False,
                                             dir=str(output.parent))
        tmp_path = Path(handle.name)
        handle.close()
        fig.savefig(tmp_path, format="png", dpi=figure_dpi,
                    facecolor=pitch.pitch_color, bbox_inches="tight")
        head = tmp_path.read_bytes()[:8]
        if not head.startswith(b"\x89PNG\r\n\x1a\n"):
            return {"ok": False, "error": "renderer produced no PNG signature"}
        if output.exists() and not overwrite:
            return {"ok": False, "error": "output appeared during render; refusing to overwrite"}
        os.replace(tmp_path, output)
        tmp_path = None
        return {"ok": True, "output_path": str(output),
                "bytes": output.stat().st_size, "pitch_type": kind,
                "half": bool(half), "points": len(clean_points), "dpi": figure_dpi}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    finally:
        if fig is not None and plt is not None:
            try:
                plt.close(fig)
            except Exception:
                pass
        if tmp_path is not None:
            try:
                tmp_path.unlink(missing_ok=True)
            except Exception:
                pass


def info() -> Dict[str, Any]:
    return {
        "number": 53,
        "name": "mplsoccer",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "offline": True,
        "backend": "matplotlib Agg (headless)",
        "pitch_types": list(PITCH_TYPES),
        "ops": ["render_pitch", "info"],
        "native_tools": ["soccer_pitch", "soccer_info"],
        "limits": {"max_points": MAX_POINTS},
        "output_policy": "new PNG only; overwrite=False by default; atomic replace",
    }


def tool_pitch(output_path: str, pitch_type: str = "statsbomb", half: bool = False,
               points: Any = None, overwrite: bool = False, dpi: int = 100) -> Dict[str, Any]:
    return render_pitch(output_path, pitch_type=pitch_type, half=half,
                        points=points, overwrite=overwrite, dpi=dpi)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "PITCH_TYPES", "render_pitch", "info",
           "tool_pitch", "tool_info"]
