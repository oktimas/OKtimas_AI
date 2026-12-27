# -*- coding: utf-8 -*-
"""OKtimas Reverse-Engineering Kit — auto-healed module (batch consolidation).

Registered slugs: ['angr', 'apktool', 'attack-navigator', 'attack-stix-data', 'awesome-malware-analysis', 'awesome-yara', 'binwalk', 'capa', 'capev2', 'capstone', 'cutter', 'detect-it-easy', 'dnspy', 'flare-floss', 'flare-vm', 'frida', 'ghidra', 'jadx', 'lief', 'malware-training-vol1', 'mwdb-core', 'oletools', 'pe-sieve', 'practical-malware-analysis-labs', 'pwndbg', 'pwntools', 'radare2', 'reverse-engineering-mytechnotalent', 'reverse-engineering-wtsx', 'sigma', 'signature-base', 'unicorn', 'volatility3', 'x64dbg', 'yara', 'yara-rules']

Never raises — silent-failure, capability-probed design (Python 3.15)."""
from __future__ import annotations

import importlib.util, json, sys, os, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SLUGS = ['angr', 'apktool', 'attack-navigator', 'attack-stix-data', 'awesome-malware-analysis', 'awesome-yara', 'binwalk', 'capa', 'capev2', 'capstone', 'cutter', 'detect-it-easy', 'dnspy', 'flare-floss', 'flare-vm', 'frida', 'ghidra', 'jadx', 'lief', 'malware-training-vol1', 'mwdb-core', 'oletools', 'pe-sieve', 'practical-malware-analysis-labs', 'pwndbg', 'pwntools', 'radare2', 'reverse-engineering-mytechnotalent', 'reverse-engineering-wtsx', 'sigma', 'signature-base', 'unicorn', 'volatility3', 'x64dbg', 'yara', 'yara-rules']

def _avail(mod: str) -> bool:
    try:
        return importlib.util.find_spec(mod) is not None
    except Exception:
        return False

HEAVY_DEFER = []

def kit_status() -> dict:
    return {
        "kit": "Reverse-Engineering Kit",
        "slugs": sorted(SLUGS),
        "heavy_defer": list(HEAVY_DEFER),
        "generated": "batch-heal",
    }

def run_capability_probe() -> dict:
    """Safe probe: report which optional deps exist; never executes repo code."""
    out = {"kit": "Reverse-Engineering Kit", "ok": True, "deps": {}}
    for dep in ['capstone', 'unicorn', 'angr']:
        out["deps"][dep] = _avail(dep)
    out["ts"] = datetime.datetime.utcnow().isoformat() + "Z"
    return out

if __name__ == "__main__":
    print(json.dumps(kit_status(), indent=1))
