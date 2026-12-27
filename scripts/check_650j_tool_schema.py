"""Prove the 650j registry tool matches its own schema (the test that broke on 650e).

`tests.test_tool_registry_contract` fails on `tool='user_batch_650e'` with
"unexpected keyword argument 'action'". That tool is another batch's. This script
runs the same check for every 650j tool so the claim "mine is clean" is proven,
not assumed.
"""
from __future__ import annotations

import importlib
import inspect
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

CANDIDATES = [
    ("brain.user_batch_650j", "tool_user_batch_650j"),
    ("brain.empire_repos", "empire_catalog"),
]


def main() -> int:
    bad = 0
    for mod_name, fn_name in CANDIDATES:
        mod = importlib.import_module(mod_name)
        fn = getattr(mod, fn_name, None)
        print(f"{mod_name}.{fn_name}: {'found' if callable(fn) else 'MISSING'}")
        if not callable(fn):
            bad += 1
            continue
        sig = inspect.signature(fn)
        params = list(sig.parameters)
        print(f"  params: {params}")
        if "action" in params:
            try:
                out = fn(action="status")
                ok = isinstance(out, dict) and out.get("ok", True)
                print(f"  action='status' -> ok={ok}")
                if not ok:
                    bad += 1
            except TypeError as exc:
                print(f"  action='status' raised: {exc}")
                bad += 1
        try:
            out = fn()
            print(f"  no-arg call -> {type(out).__name__}")
        except TypeError as exc:
            print(f"  no-arg call raised: {exc}")
            bad += 1

    # every 650j empire tool must accept op=..., which is what the registry sends
    from brain import empire_repos as er
    specs = [s for s in er.specs() if str(s.get("list_id")) == "650j"]
    tools = er.tools()
    fails = []
    for s in specs:
        key = "empire_" + er.slug_of(s)
        fn = tools.get(key, {}).get("func")
        if not callable(fn):
            fails.append((key, "not callable"))
            continue
        try:
            fn(op="demo")
        except TypeError as exc:
            fails.append((key, f"TypeError: {exc}"))
    print(f"\n650j empire tools checked: {len(specs)} | failures: {len(fails)}")
    for k, why in fails[:10]:
        print("  ", k, why)
    bad += len(fails)
    print("\nRESULT:", "PASS" if bad == 0 else f"FAIL ({bad})")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
