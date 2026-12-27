# -*- coding: utf-8 -*-
"""OKtimas MLOps Kit — auto-healed module (batch consolidation).

Registered slugs: ['awesome-mlops', 'bentoml', 'feast', 'kserve', 'kubeflow', 'machine-learning-systems-design', 'made-with-ml', 'mlflow', 'mlops-zoomcamp']

Never raises — silent-failure, capability-probed design (Python 3.15)."""
from __future__ import annotations

import importlib.util, json, sys, os, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SLUGS = ['awesome-mlops', 'bentoml', 'feast', 'kserve', 'kubeflow', 'machine-learning-systems-design', 'made-with-ml', 'mlflow', 'mlops-zoomcamp']

def _avail(mod: str) -> bool:
    try:
        return importlib.util.find_spec(mod) is not None
    except Exception:
        return False

HEAVY_DEFER = ['mlops-zoomcamp', 'awesome-mlops', 'machine-learning-systems-design']

def kit_status() -> dict:
    return {
        "kit": "MLOps Kit",
        "slugs": sorted(SLUGS),
        "heavy_defer": list(HEAVY_DEFER),
        "generated": "batch-heal",
    }

def run_capability_probe() -> dict:
    """Safe probe: report which optional deps exist; never executes repo code."""
    out = {"kit": "MLOps Kit", "ok": True, "deps": {}}
    for dep in ['mlflow', 'dvc', 'evidently']:
        out["deps"][dep] = _avail(dep)
    out["ts"] = datetime.datetime.utcnow().isoformat() + "Z"
    return out

if __name__ == "__main__":
    print(json.dumps(kit_status(), indent=1))
