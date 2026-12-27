# -*- coding: utf-8 -*-
"""OKtimas Data Kit — auto-healed module (batch consolidation).

Registered slugs: ['airflow', 'awesome-data-engineering', 'data-engineering-zoomcamp', 'dbt-core', 'delta', 'great-expectations', 'iceberg', 'kafka', 'openlineage', 'spark']

Never raises — silent-failure, capability-probed design (Python 3.15)."""
from __future__ import annotations

import importlib.util, json, sys, os, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SLUGS = ['airflow', 'awesome-data-engineering', 'data-engineering-zoomcamp', 'dbt-core', 'delta', 'great-expectations', 'iceberg', 'kafka', 'openlineage', 'spark']

def _avail(mod: str) -> bool:
    try:
        return importlib.util.find_spec(mod) is not None
    except Exception:
        return False

HEAVY_DEFER = ['data-engineering-zoomcamp', 'awesome-data-engineering']

def kit_status() -> dict:
    return {
        "kit": "Data Kit",
        "slugs": sorted(SLUGS),
        "heavy_defer": list(HEAVY_DEFER),
        "generated": "batch-heal",
    }

def run_capability_probe() -> dict:
    """Safe probe: report which optional deps exist; never executes repo code."""
    out = {"kit": "Data Kit", "ok": True, "deps": {}}
    for dep in ['pandas', 'polars', 'pyarrow', 'duckdb']:
        out["deps"][dep] = _avail(dep)
    out["ts"] = datetime.datetime.utcnow().isoformat() + "Z"
    return out

if __name__ == "__main__":
    print(json.dumps(kit_status(), indent=1))
