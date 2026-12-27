"""AquaCrop-OSPy — crop water productivity, native OKTIMAS integration (repo #59).

Upstream: https://github.com/aquacropos/aquacrop
License: **Apache-2.0** (verified via GitHub API 2026-12-07). Source is NOT
vendored; installed package ``aquacrop==3.1.2`` is wrapped.

Op
    simulate(crop, soil, days, ...)   real AquaCrop simulation with synthetic or
                                      caller-supplied daily weather; offline.

Honest limits
    * Weather can be supplied as a list of per-day dicts; otherwise a simple
      synthetic profile is generated (documented, deterministic).
    * Output is the harvest summary (yield, irrigation), not full phenology.
    * Import is lazy (heavy package) so registry import stays fast.

Safety
    * Fully offline; no sockets.
    * Bounds: days 30..365, temps -20..60, ET 0..15, rain 0..500 mm/day.
    * Errors -> ``{"ok": False, "error": ...}``; never raises into the loop.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO = "https://github.com/aquacropos/aquacrop"
PACKAGE = "aquacrop"
PINNED_VERSION = "3.1.2"
LICENSE = "Apache-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == Apache-2.0 (2026-12-07)"
MAX_DAYS = 365
MIN_DAYS = 30

try:  # presence probe only — heavy import stays lazy
    from importlib import metadata as _md

    INSTALLED_VERSION = _md.version("aquacrop")
    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
except BaseException as exc:  # pragma: no cover
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 80) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _num(value: Any, name: str, low: float, high: float) -> float:
    try:
        v = float(value)
    except Exception as exc:
        raise ValueError(f"{name} must be a number") from exc
    if not low <= v <= high:
        raise ValueError(f"{name} must be within {low}..{high}")
    return v


def _weather(days: int, min_temp: float, max_temp: float,
             rain_mm: float, et_mm: float,
             weather: Optional[List[Dict[str, Any]]] = None) -> Any:
    import pandas as pd  # lazy

    dates = pd.date_range("2024-01-01", periods=days)
    if weather:
        rows = []
        for idx, item in enumerate(weather[:days]):
            if not isinstance(item, dict):
                raise ValueError(f"weather[{idx}] must be a mapping")
            rows.append({
                "MinTemp": _num(item.get("min_temp", min_temp), "min_temp", -20, 60),
                "MaxTemp": _num(item.get("max_temp", max_temp), "max_temp", -20, 60),
                "Precipitation": _num(item.get("rain_mm", rain_mm), "rain_mm", 0, 500),
                "ReferenceET": _num(item.get("et_mm", et_mm), "et_mm", 0, 15),
                "Date": dates[idx],
            })
        if len(rows) < days:
            raise ValueError("weather list is shorter than days")
        frame = pd.DataFrame(rows)
    else:
        frame = pd.DataFrame({
            "MinTemp": [float(min_temp)] * days,
            "MaxTemp": [float(max_temp)] * days,
            "Precipitation": [float(rain_mm)] * days,
            "ReferenceET": [float(et_mm)] * days,
            "Date": dates,
        })
    return frame, dates


def _run_isolated(params: Dict[str, Any], timeout: int = 300) -> Dict[str, Any]:
    """Run one simulation in a fresh interpreter.

    AquaCrop-OSPy keeps process-global clock/params state; a second in-process
    run can fail with bogus dates (measured: '1990/2/29'). One process per
    simulation is the only honest fix, and it also reclaims memory.
    """
    import json
    import os
    import subprocess
    import sys

    base = str(Path(__file__).resolve().parents[1])
    code = (
        "import json,sys;"
        "from brain.aquacrop_integration import _simulate_inprocess as f;"
        "p=json.load(sys.stdin);"
        "r=f(**p);"
        "sys.stdout.write('OKJSON:'+json.dumps(r))"
    )
    env = dict(os.environ)
    env["PYTHONPATH"] = base + os.pathsep + env.get("PYTHONPATH", "")
    try:
        proc = subprocess.run([sys.executable, "-c", code], input=json.dumps(params),
                              capture_output=True, text=True, timeout=timeout,
                              cwd=base, env=env)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"simulation timed out after {timeout}s"}
    out = proc.stdout or ""
    marker = out.rfind("OKJSON:")
    if marker < 0:
        detail = (proc.stderr or out).strip()[-800:]
        return {"ok": False, "error": f"simulation process failed ({proc.returncode}): {detail}"}
    try:
        return json.loads(out[marker + len("OKJSON:"):])
    except Exception as exc:
        return {"ok": False, "error": f"simulation returned invalid JSON: {exc}"}


def simulate(crop: str = "Wheat", soil: str = "SandyLoam", days: Any = 150,
             planting: str = "01/01", rain_mm: Any = 0, et_mm: Any = 3,
             min_temp: Any = 8, max_temp: Any = 30,
             weather: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """Run a real AquaCrop simulation in an isolated process (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"aquacrop not installed ({LOAD_ERROR})"}
    try:
        total_days = int(days)
    except Exception:
        return {"ok": False, "error": "days must be an integer"}
    if not MIN_DAYS <= total_days <= MAX_DAYS:
        return {"ok": False, "error": f"days must be within {MIN_DAYS}..{MAX_DAYS}"}
    crop_name = _text(crop, 60) or "Wheat"
    soil_name = _text(soil, 60) or "SandyLoam"
    plant = _text(planting, 10) or "01/01"
    if not re.match(r"^\d{2}/\d{2}$", plant):
        return {"ok": False, "error": "planting must look like MM/DD"}
    # Fail fast on bad numbers before paying the subprocess cost.
    try:
        rain = _num(rain_mm, "rain_mm", 0, 500)
        et = _num(et_mm, "et_mm", 0, 15)
        tmin = _num(min_temp, "min_temp", -20, 60)
        tmax = _num(max_temp, "max_temp", -20, 60)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    if tmax < tmin:
        return {"ok": False, "error": "max_temp must be >= min_temp"}
    if weather is not None and not isinstance(weather, list):
        return {"ok": False, "error": "weather must be a list of per-day mappings"}
    params = {"crop": crop_name, "soil": soil_name, "days": total_days,
              "planting": plant, "rain_mm": rain, "et_mm": et,
              "min_temp": tmin, "max_temp": tmax, "weather": weather}
    return _run_isolated(params)


def _simulate_inprocess(crop: str = "Wheat", soil: str = "SandyLoam", days: int = 150,
                        planting: str = "01/01", rain_mm: float = 0, et_mm: float = 3,
                        min_temp: float = 8, max_temp: float = 30,
                        weather: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """Actual simulation body — only called in a fresh process (see _run_isolated)."""
    try:
        frame, dates = _weather(int(days), float(min_temp), float(max_temp),
                                float(rain_mm), float(et_mm), weather)
        from aquacrop import (AquaCropModel, Crop, InitialWaterContent,  # type: ignore
                              Soil)

        model = AquaCropModel(
            sim_start_time=dates[0].strftime("%Y/%m/%d"),
            sim_end_time=dates[-1].strftime("%Y/%m/%d"),
            weather_df=frame,
            soil=Soil(soil),
            crop=Crop(crop, planting_date=planting),
            initial_water_content=InitialWaterContent(value=["FC"]),
        )
        model.run_model(till_termination=True)
        results = model.get_simulation_results()
        if results is None or getattr(results, "empty", True):
            return {"ok": True, "seasons": 0, "crop": crop, "soil": soil,
                    "days": int(days), "harvests": [],
                    "weather_source": "caller" if weather else "synthetic-profile"}
        harvests = []
        for row in results.to_dict(orient="records"):
            harvests.append({
                "season": int(row.get("Season", 0) or 0),
                "crop": _text(row.get("crop Type"), 60),
                "harvest_date": _text(row.get("Harvest Date (YYYY/MM/DD)"), 20),
                "dry_yield_t_ha": round(float(row.get("Dry yield (tonne/ha)", 0) or 0), 3),
                "fresh_yield_t_ha": round(float(row.get("Fresh yield (tonne/ha)", 0) or 0), 3),
                "yield_potential_t_ha": round(float(row.get("Yield potential (tonne/ha)", 0) or 0), 3),
                "seasonal_irrigation_mm": round(float(row.get("Seasonal irrigation (mm)", 0) or 0), 1),
            })
        return {"ok": True, "seasons": len(harvests), "crop": crop,
                "soil": soil, "days": int(days), "harvests": harvests,
                "weather_source": "caller" if weather else "synthetic-profile"}
    except Exception as exc:
        message = f"{type(exc).__name__}: {exc}"
        if "DateParseError" in message or "1990" in message:
            message += (" | hint: AquaCrop needs a run long enough for the crop cycle; "
                        "try days>=120 (short runs can hit an upstream date bug)")
        return {"ok": False, "error": message}


def info() -> Dict[str, Any]:
    return {
        "number": 59,
        "name": "AquaCrop-OSPy",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "offline": True,
        "ops": ["simulate", "info"],
        "native_tools": ["aquacrop_simulate", "aquacrop_info"],
        "limits": {"min_days": MIN_DAYS, "max_days": MAX_DAYS},
        "notes": "synthetic weather is deterministic; caller weather overrides per day",
    }


def tool_simulate(crop: str = "Wheat", soil: str = "SandyLoam", days: Any = 150,
                  rain_mm: Any = 0, et_mm: Any = 3) -> Dict[str, Any]:
    return simulate(crop, soil, days, rain_mm=rain_mm, et_mm=et_mm)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "simulate", "info", "tool_simulate", "tool_info"]
