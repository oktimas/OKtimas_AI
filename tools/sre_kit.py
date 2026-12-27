# -*- coding: utf-8 -*-
"""OKtimas SRE Kit — auto-healed module (batch consolidation).

Registered slugs: ['awesome-scalability', 'awesome-sre', 'chaosmonkey', 'howtheysre', 'kubernetes-the-hard-way', 'litmus', 'og-aws', 'opentelemetry-collector', 'pulumi', 'sre-interview-prep-guide', 'system-design-101']

Never raises — silent-failure, capability-probed design (Python 3.15)."""
from __future__ import annotations

import importlib.util, json, sys, os, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SLUGS = ['awesome-scalability', 'awesome-sre', 'chaosmonkey', 'howtheysre', 'kubernetes-the-hard-way', 'litmus', 'og-aws', 'opentelemetry-collector', 'pulumi', 'sre-interview-prep-guide', 'system-design-101']

def _avail(mod: str) -> bool:
    try:
        return importlib.util.find_spec(mod) is not None
    except Exception:
        return False

HEAVY_DEFER = ['awesome-sre', 'howtheysre', 'chaosmonkey', 'sre-interview-prep-guide', 'system-design-101', 'kubernetes-the-hard-way']

def kit_status() -> dict:
    return {
        "kit": "SRE Kit",
        "slugs": sorted(SLUGS),
        "heavy_defer": list(HEAVY_DEFER),
        "generated": "batch-heal",
    }

def run_capability_probe() -> dict:
    """Safe probe: report which optional deps exist; never executes repo code."""
    out = {"kit": "SRE Kit", "ok": True, "deps": {}}
    for dep in ['prometheus_client', 'psutil']:
        out["deps"][dep] = _avail(dep)
    out["ts"] = datetime.datetime.utcnow().isoformat() + "Z"
    return out

if __name__ == "__main__":
    print(json.dumps(kit_status(), indent=1))
