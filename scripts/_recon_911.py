"""One-off recon: discover OKtimas integration truth (read-only).

Run: python scripts/_recon_911.py
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def size(p: Path) -> str:
    try:
        return f"{p.stat().st_size // 1024} KB"
    except OSError:
        return "?"


def peek_json(rel: str, sample_keys: int = 3) -> None:
    p = ROOT / rel
    print("=" * 78)
    if not p.exists():
        print(f"[MISSING] {rel}")
        return
    print(f"{rel}  ({size(p)})")
    try:
        data = json.loads(p.read_text(encoding="utf-8", errors="replace"))
    except Exception as exc:  # noqa: BLE001
        print(f"  [unparsable] {exc}")
        return
    if isinstance(data, dict):
        keys = list(data.keys())
        print(f"  dict: {len(keys)} keys; first: {keys[:10]}")
        for k in keys[:sample_keys]:
            v = data[k]
            ln = len(v) if hasattr(v, "__len__") else ""
            print(f"    {k!r} -> {type(v).__name__} {ln}")
            if isinstance(v, dict):
                print(f"      subkeys: {list(v.keys())[:12]}")
                for kk in list(v.keys())[:2]:
                    print(f"      {kk!r} = {repr(v[kk])[:240]}")
            elif isinstance(v, list) and v:
                print(f"      [0] = {repr(v[0])[:300]}")
    elif isinstance(data, list):
        print(f"  list: {len(data)} items")
        for i in range(min(sample_keys, len(data))):
            print(f"    [{i}] = {repr(data[i])[:300]}")


def count_pattern(pattern: str, base: str = ".") -> int:
    p = ROOT / base
    rx = re.compile(pattern)
    n = 0
    for f in p.rglob("*"):
        if f.is_file() and rx.search(f.name):
            n += 1
    return n


def main() -> int:
    print(f"ROOT = {ROOT}")
    print(f"python = {sys.version.split()[0]}")

    for rel in (
        "docs/oktimas_repo_queue.json",
        "docs/repo_truth_integrated.json",
        "docs/EMPIRE_STATUS.json",
        "memory-bank/registry_freeze_v1.json",
        "repo_sync/state/repo_sync_state.json",
    ):
        peek_json(rel)

    print("=" * 78)
    print("INTEGRATION SURFACE COUNTS")
    surfaces = {
        "brain/*_integration.py": ("brain", r"_integration\.py$"),
        "brain/*_layer.py": ("brain", r"_layer\.py$"),
        "root/*_integration.py": (".", r"_integration\.py$"),
        "integrations/**": ("integrations", r"."),
        "repos/*": ("repos", r"."),
        "external/*": ("external", r"."),
        "tools/*.py": ("tools", r"\.py$"),
        "skills/**": ("skills", r"."),
        "tests/*.py": ("tests", r"\.py$"),
    }
    for label, (base, pat) in surfaces.items():
        print(f"  {label:32} {count_pattern(pat, base)}")

    print("=" * 78)
    print("REGISTRY-LIKE FILES (name scan)")
    hits = []
    for f in ROOT.rglob("*"):
        if not f.is_file():
            continue
        name = f.name.lower()
        if any(t in name for t in ("tool_registry", "registry.json", "tool_census", "capability_registry", "repo_registry")):
            if any(part in str(f) for part in ("node_modules", "__pycache__", ".git", "_pylibs", "_vendor")):
                continue
            hits.append(f.relative_to(ROOT))
    for h in sorted(hits)[:40]:
        print(f"  {h}")
    print(f"  total={len(hits)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
