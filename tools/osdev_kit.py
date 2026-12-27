# -*- coding: utf-8 -*-
"""OKtimas OS-Dev Kit — auto-healed module (batch consolidation).

Registered slugs: ['amaranth', 'basic-verilog', 'blog-os', 'chisel', 'cocotb', 'fusesoc', 'ghdl', 'hdl-awesome', 'ibex', 'iverilog', 'litex', 'nextpnr', 'operating-system-in-1000-lines', 'os-tutorial', 'spinalhdl', 'verible', 'verilator', 'verilog-axi', 'vunit', 'xv6-public', 'yosys']

Never raises — silent-failure, capability-probed design (Python 3.15)."""
from __future__ import annotations

import importlib.util, json, sys, os, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SLUGS = ['amaranth', 'basic-verilog', 'blog-os', 'chisel', 'cocotb', 'fusesoc', 'ghdl', 'hdl-awesome', 'ibex', 'iverilog', 'litex', 'nextpnr', 'operating-system-in-1000-lines', 'os-tutorial', 'spinalhdl', 'verible', 'verilator', 'verilog-axi', 'vunit', 'xv6-public', 'yosys']

def _avail(mod: str) -> bool:
    try:
        return importlib.util.find_spec(mod) is not None
    except Exception:
        return False

HEAVY_DEFER = []

def kit_status() -> dict:
    return {
        "kit": "OS-Dev Kit",
        "slugs": sorted(SLUGS),
        "heavy_defer": list(HEAVY_DEFER),
        "generated": "batch-heal",
    }

def run_capability_probe() -> dict:
    """Safe probe: report which optional deps exist; never executes repo code."""
    out = {"kit": "OS-Dev Kit", "ok": True, "deps": {}}
    for dep in ['pyelftools', 'pefile']:
        out["deps"][dep] = _avail(dep)
    out["ts"] = datetime.datetime.utcnow().isoformat() + "Z"
    return out

if __name__ == "__main__":
    print(json.dumps(kit_status(), indent=1))
