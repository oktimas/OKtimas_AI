"""CodeCarbon — compute emissions, native OKTIMAS integration (repo #290).

Upstream: https://github.com/mlco2/codecarbon (MIT, verified via GitHub API
2026-12-10). Independent implementation of the emissions maths and CodeCarbon's
public CSV export contract; no upstream code is copied.

Ops (offline, deterministic)
    emissions_kg(energy_kwh, intensity_g_per_kwh)  CO2e from energy
    parse_emissions_csv(text)                      emissions.csv -> runs
    summarize(runs)                                totals by project/country
    info()

Safety
    * Fully offline; no tracking daemon needed.
    * Input caps (2 MB, 5,000 rows); errors -> {"ok": False}.
"""

from __future__ import annotations

import csv
import io
import re
from typing import Any, Dict, List

REPO = "https://github.com/mlco2/codecarbon"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-10)"
MAX_TEXT = 2_000_000
MAX_ROWS = 5_000


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _num(value: Any) -> float:
    try:
        return float(value)
    except Exception:
        return 0.0


def emissions_kg(energy_kwh: Any, intensity_g_per_kwh: Any) -> Dict[str, Any]:
    """CO2-equivalent emissions: kWh x gCO2e/kWh -> kg (offline)."""
    try:
        kwh = float(energy_kwh)
        intensity = float(intensity_g_per_kwh)
    except Exception:
        return {"ok": False, "error": "energy and intensity must be numbers"}
    if kwh < 0 or intensity < 0:
        return {"ok": False, "error": "values must be non-negative"}
    if kwh > 1e9 or intensity > 1e5:
        return {"ok": False, "error": "values out of range"}
    kg = kwh * intensity / 1000.0
    return {"ok": True, "energy_kwh": round(kwh, 6),
            "intensity_g_per_kwh": intensity,
            "emissions_kg": round(kg, 9),
            "emissions_g": round(kg * 1000, 6)}


def parse_emissions_csv(payload: str) -> Dict[str, Any]:
    """Parse a CodeCarbon emissions.csv export (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
    reader = csv.DictReader(io.StringIO(payload.lstrip("\ufeff")))
    if not reader.fieldnames:
        return {"ok": False, "error": "empty CSV"}
    required = {"emissions", "energy_consumed"}
    missing = required - {_text(f, 80).strip() for f in reader.fieldnames}
    if missing:
        return {"ok": False, "error": f"missing columns: {sorted(missing)}"}
    runs: List[Dict[str, Any]] = []
    for index, row in enumerate(reader):
        if index >= MAX_ROWS:
            break
        runs.append({
            "timestamp": _text(row.get("timestamp"), 40),
            "project": _text(row.get("project_name"), 200),
            "run_id": _text(row.get("run_id"), 120),
            "duration_seconds": _num(row.get("duration")),
            "emissions_kg": round(_num(row.get("emissions")), 9),
            "energy_kwh": round(_num(row.get("energy_consumed")), 9),
            "country": _text(row.get("country_name") or row.get("country_iso_code"), 80),
            "region": _text(row.get("region"), 80),
            "gpu_model": _text(row.get("gpu_model"), 120),
            "cpu_model": _text(row.get("cpu_model"), 200),
        })
    return {"ok": True, "count": len(runs), "runs": runs}


def summarize(runs: Any) -> Dict[str, Any]:
    """Totals by project/country from parsed runs (offline)."""
    if not isinstance(runs, (list, tuple)):
        return {"ok": False, "error": "runs must be a list"}
    total_kg = total_kwh = total_seconds = 0.0
    by_project: Dict[str, float] = {}
    by_country: Dict[str, float] = {}
    for run in runs:
        if not isinstance(run, dict):
            continue
        kg = _num(run.get("emissions_kg"))
        kwh = _num(run.get("energy_kwh"))
        total_kg += kg
        total_kwh += kwh
        total_seconds += _num(run.get("duration_seconds"))
        project = _text(run.get("project"), 200) or "(none)"
        by_project[project] = by_project.get(project, 0.0) + kg
        country = _text(run.get("country"), 80) or "(unknown)"
        by_country[country] = by_country.get(country, 0.0) + kg
    ordered_projects = sorted(by_project.items(), key=lambda kv: (-kv[1], kv[0]))[:20]
    ordered_countries = sorted(by_country.items(), key=lambda kv: (-kv[1], kv[0]))[:20]
    return {"ok": True, "runs": len(runs),
            "total_emissions_kg": round(total_kg, 6),
            "total_energy_kwh": round(total_kwh, 6),
            "total_seconds": round(total_seconds, 1),
            "by_project": [{"project": k, "emissions_kg": round(v, 6)} for k, v in ordered_projects],
            "by_country": [{"country": k, "emissions_kg": round(v, 6)} for k, v in ordered_countries]}


def info() -> Dict[str, Any]:
    return {
        "number": 290,
        "name": "CodeCarbon",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["emissions_kg", "parse_emissions_csv", "summarize", "info"],
        "native_tools": ["carbon_math", "carbon_parse", "carbon_summary", "carbon_info"],
        "limits": {"max_rows": MAX_ROWS},
        "note": "independent emissions maths + CSV-contract parser",
    }


def tool_math(energy_kwh: Any, intensity_g_per_kwh: Any) -> Dict[str, Any]:
    return emissions_kg(energy_kwh, intensity_g_per_kwh)


def tool_parse(payload: str) -> Dict[str, Any]:
    return parse_emissions_csv(payload)


def tool_summary(runs: Any) -> Dict[str, Any]:
    return summarize(runs)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "emissions_kg", "parse_emissions_csv",
           "summarize", "info", "tool_math", "tool_parse", "tool_summary", "tool_info"]
