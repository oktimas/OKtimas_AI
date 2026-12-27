# -*- coding: utf-8 -*-
"""OKtimas Compiler Kit — auto-healed module (batch consolidation).

Registered slugs: ['acwj', 'antlr4', 'awesome-compilers', 'chibicc', 'craftinginterpreters', 'llvm-project', 'mold', 'rust-lang', 'tree-sitter', 'wasmtime']

Never raises — silent-failure, capability-probed design (Python 3.15)."""
from __future__ import annotations

import importlib.util, json, sys, os, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SLUGS = ['acwj', 'antlr4', 'awesome-compilers', 'chibicc', 'craftinginterpreters', 'llvm-project', 'mold', 'rust-lang', 'tree-sitter', 'wasmtime']

def _avail(mod: str) -> bool:
    try:
        return importlib.util.find_spec(mod) is not None
    except Exception:
        return False

HEAVY_DEFER = []

def kit_status() -> dict:
    return {
        "kit": "Compiler Kit",
        "slugs": sorted(SLUGS),
        "heavy_defer": list(HEAVY_DEFER),
        "generated": "batch-heal",
    }

def run_capability_probe() -> dict:
    """Safe probe: report which optional deps exist; never executes repo code."""
    out = {"kit": "Compiler Kit", "ok": True, "deps": {}}
    for dep in ['llvmlite', 'numba']:
        out["deps"][dep] = _avail(dep)
    out["ts"] = datetime.datetime.utcnow().isoformat() + "Z"
    return out

if __name__ == "__main__":
    print(json.dumps(kit_status(), indent=1))
