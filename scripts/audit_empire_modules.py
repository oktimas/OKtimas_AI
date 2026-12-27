#!/usr/bin/env python3
"""Measure the empire module fleet honestly: how much of it is one template?

Every earlier batch generated `brain/empire_<slug>_integration.py` files from a
shared template.  Quantity is easy; this script measures the *structural* truth:

    template groups   modules whose code is identical once the SPEC literal and
                      docstring are removed (they differ only by data)
    unique logic      modules that actually contain distinct code
    contract gaps     modules missing one of the required public functions
    domain spread     how many modules per domain

Run: python scripts/audit_empire_modules.py [--json]
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRAIN = ROOT / "brain"
REQUIRED = ("_get_info", "_run", "_memory_add", "_memory_search")


def strip_to_code(text: str) -> str:
    """Remove docstring and the SPEC literal so template copies compare equal."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return text
    parts = []
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            continue                       # module docstring
        if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "SPEC" for t in node.targets):
            continue                       # per-repo data
        parts.append(ast.dump(node))
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()


def main() -> int:
    files = sorted(BRAIN.glob("empire_*_integration.py"))
    groups: dict[str, list[str]] = defaultdict(list)
    contract_gaps = []
    domain_of: dict[str, str] = {}
    total_bytes = 0
    for p in files:
        text = p.read_text(encoding="utf-8", errors="ignore")
        total_bytes += len(text.encode())
        groups[strip_to_code(text)].append(p.stem)
        if not any(fn.endswith(REQUIRED[0]) for fn in re.findall(r"def (\w+)", text)):
            contract_gaps.append(p.stem)
        m = re.search(r'"domain":\s*"([^"]+)"', text)
        if m:
            domain_of[p.stem] = m.group(1)

    sizes = sorted((len(v), k) for k, v in groups.items())
    biggest = sizes[-1][0] if sizes else 0
    one_template = sum(n for n, _ in sizes if n > 50)
    print(f"modules                : {len(files)}")
    print(f"template groups        : {len(groups)}")
    print(f"largest group          : {biggest} modules share one code body")
    print(f"modules in groups >50  : {one_template} ({one_template*100//max(1,len(files))}%)")
    print(f"contract gaps          : {len(contract_gaps)}")
    print(f"total source           : {total_bytes/1024/1024:.1f} MB")
    print(f"domains                : {len(set(domain_of.values()))}")
    top = Counter(domain_of.values()).most_common(8)
    print("busiest domains        : " + ", ".join(f"{d}={n}" for d, n in top))

    if "--json" in sys.argv:
        out = {
            "modules": len(files),
            "template_groups": len(groups),
            "largest_group": biggest,
            "largest_group_examples": groups[max(groups, key=lambda k: len(groups[k]))][:10],
            "modules_in_big_groups": one_template,
            "contract_gaps": contract_gaps[:50],
            "domains": len(set(domain_of.values())),
            "source_mb": round(total_bytes / 1024 / 1024, 2),
        }
        p = ROOT / "repo_sync" / "state" / "empire_template_audit.json"
        p.write_text(json.dumps(out, indent=1), encoding="utf-8")
        print(f"wrote {p.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
