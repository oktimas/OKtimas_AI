"""Check tools/__init__.py lazy exports against the files on disk.

The 2026-12-18 quarantine moved 8 quant tool modules to _quarantine/ but did not
update tools/__init__.py `_EXPORTS`, so those names would raise at import time.
This script lists every entry, whether the target module exists, and whether the
target attribute exists (imported safely).

Run: python scripts/check_tools_exports.py
"""
from __future__ import annotations

import ast
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

INIT = ROOT / "tools" / "__init__.py"


def parse_exports() -> dict[str, tuple[str, str]]:
    src = INIT.read_text(encoding="utf-8", errors="ignore")
    tree = ast.parse(src)
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            for k, v in zip(node.keys, node.values):
                if (isinstance(k, ast.Constant) and isinstance(k.value, str)
                        and isinstance(v, ast.Tuple) and len(v.elts) == 2
                        and all(isinstance(e, ast.Constant) for e in v.elts)):
                    out[k.value] = (v.elts[0].value, v.elts[1].value)
    return out


def main() -> int:
    exports = parse_exports()
    print(f"exports: {len(exports)}")
    missing_module, missing_attr, ok = [], [], []
    for name, (mod, attr) in exports.items():
        if mod.startswith("."):
            path = ROOT / "tools" / (mod[1:].replace(".", "/") + ".py")
        else:
            path = ROOT / (mod.replace(".", "/") + ".py")
            path = path if path.suffix == ".py" else path / "__init__.py"
        if not path.exists():
            missing_module.append((name, mod, str(path.relative_to(ROOT))))
            continue
        try:
            m = importlib.import_module("tools" + mod if mod.startswith(".") else mod)
            if not hasattr(m, attr):
                missing_attr.append((name, mod, attr))
            else:
                ok.append(name)
        except Exception as exc:  # noqa: BLE001
            missing_attr.append((name, mod, f"{type(exc).__name__}: {exc}"))
    print(f"ok: {len(ok)} | missing module: {len(missing_module)} | bad attr: {len(missing_attr)}")
    for name, mod, path in missing_module:
        print(f"  MISSING MODULE  {name:20s} -> {mod:24s} ({path})")
    for item in missing_attr:
        print("  BAD ATTR       ", item)
    return 0 if not missing_module and not missing_attr else 1


if __name__ == "__main__":
    raise SystemExit(main())
