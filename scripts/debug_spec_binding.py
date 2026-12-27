"""Why does the repair module think the broken tools are fine? Show the truth."""
from __future__ import annotations

import inspect
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

NAMES = ("erpnext_get_doc", "create_aider_session", "beancount_query")


def main() -> int:
    from brain.tool_registry import TOOLS

    for name in NAMES:
        spec = TOOLS.get(name, {})
        fn = spec.get("func")
        print(f"\n{name}")
        print(f"  spec params : {spec.get('params')}")
        print(f"  func type   : {type(fn).__name__} module={getattr(fn, '__module__', '?')}")
        print(f"  has _resolve: {callable(getattr(fn, '_resolve', None))}")
        resolved = None
        if callable(getattr(fn, "_resolve", None)):
            try:
                resolved = fn._resolve()
                print(f"  resolved    : {getattr(resolved, '__module__', '?')}."
                      f"{getattr(resolved, '__qualname__', '?')}")
            except Exception as exc:  # noqa: BLE001
                print(f"  resolve FAIL: {type(exc).__name__}: {exc}")
        else:
            resolved = fn
        if callable(resolved):
            try:
                sig = inspect.signature(resolved)
                print(f"  signature   : {sig}")
                kinds = {p.name: str(p.kind) for p in sig.parameters.values()}
                print(f"  param kinds : {kinds}")
            except Exception as exc:  # noqa: BLE001
                print(f"  signature FAIL: {exc}")
        # what the census does
        accepted, has_kwargs = set(), False
        try:
            for p in inspect.signature(resolved).parameters.values():
                if p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY):
                    accepted.add(p.name)
                elif p.kind == p.VAR_KEYWORD:
                    has_kwargs = True
        except Exception:  # noqa: BLE001
            pass
        declared = set(spec.get("params") or [])
        print(f"  census: accepted={sorted(accepted)} has_kwargs={has_kwargs} "
              f"extra={sorted(declared - accepted)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
