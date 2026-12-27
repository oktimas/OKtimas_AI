# -*- coding: utf-8 -*-
"""Galaxy mission meter — "hum mission tak kitna pohonche?" ka honest jawab.

Usage:
    python -m scripts.galaxy.status              # fast (registry probe nahi)
    python -m scripts.galaxy.status --registry   # asli tool registry bhi probe karo
    python -m scripts.galaxy.status --json       # machine-readable
"""
from __future__ import annotations

import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

DATA = os.path.join(BASE, "data", "galaxy")


def _load(name: str, default):
    path = os.path.join(DATA, name)
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:  # noqa: BLE001
            return default
    return default


def collect(registry_probe: bool = False) -> dict:
    from brain.galaxy import base
    from scripts.galaxy import manifest as mf

    rows = mf.load_entries()
    meta = _load("meta.json", {})
    clones = _load("clones.json", {"repos": {}})
    repo_rows = [r for r in rows if r["kind"] == "repo"]
    specs = base.list_specs()

    lic: dict[str, int] = {}
    pol: dict[str, int] = {}
    for s in specs:
        key = s.get("license") or "unknown"
        lic[key] = lic.get(key, 0) + 1
        p = s.get("license_policy") or "?"
        pol[p] = pol.get(p, 0) + 1

    cloned_rows = [v for v in (clones.get("repos") or {}).values() if v.get("path")]
    online = [v for v in cloned_rows if os.path.exists(v.get("path") or "")]
    out = {
        "manifest": {
            "total": len(rows),
            "repo": len(repo_rows),
            "skip": sum(1 for r in rows if r["kind"] == "skip"),
            "org": sum(1 for r in rows if r["kind"] == "org"),
            "builtin": sum(1 for r in rows if r["kind"] == "builtin"),
        },
        "metadata": {
            "cached": len(meta),
            "resolved": sum(1 for v in meta.values() if v.get("full_name")),
            "not_found": sum(1 for v in meta.values() if v.get("http_status") in (404, 451)),
            "archived": sum(1 for v in meta.values() if v.get("archived")),
            "licenses": dict(sorted(lic.items(), key=lambda kv: -kv[1])),
        },
        "catalog": {
            "specs": len(specs),
            "license_policy": pol,
            "tools": len(specs),
        },
        "clones": {
            "cloned": len(cloned_rows),
            "online": len(online),
            "offline": len(cloned_rows) - len(online),
            "pending": len(repo_rows) - len(cloned_rows),
            "bytes": sum(int(v.get("bytes") or 0) for v in cloned_rows),
            "methods": _count(v.get("method") for v in cloned_rows),
        },
    }
    if registry_probe:
        try:
            from brain.tool_registry import TOOLS
            out["registry"] = {
                "total_tools": len(TOOLS),
                "galaxy_tools": sum(1 for k in TOOLS if k.startswith("galaxy_")),
            }
        except Exception as exc:  # noqa: BLE001
            out["registry"] = {"error": f"{type(exc).__name__}: {exc}"}
    return out


def _count(values) -> dict:
    out: dict[str, int] = {}
    for v in values:
        v = v or "unknown"
        out[v] = out.get(v, 0) + 1
    return out


def print_report(data: dict) -> None:
    m, md, cat, cl = data["manifest"], data["metadata"], data["catalog"], data["clones"]
    print("=" * 66)
    print(" OKTIMAS GALAXY — MISSION METER (890-repo list)")
    print("=" * 66)
    print(f" manifest      : {m['total']} entries | repo {m['repo']} | skip {m['skip']} | "
          f"org {m['org']} | builtin {m['builtin']}")
    print(f" metadata      : {md['resolved']}/{m['repo']} resolved | 404 {md['not_found']} | "
          f"archived {md['archived']}")
    print(f" catalog       : {cat['specs']}/{m['repo']} repos integrated "
          f"({cat['specs'] / max(1, m['repo']) * 100:.1f}%)")
    print(f" tools         : {cat['tools']} galaxy tools registered")
    print(f" clones        : {cl['cloned']}/{m['repo']} recorded "
          f"({cl['bytes'] / 1024 / 1024:.1f} MB) | online {cl['online']} | "
          f"offline {cl['offline']} | pending {cl['pending']}")
    print(f" clone methods : {cl['methods']}")
    if "registry" in data:
        r = data["registry"]
        print(f" registry      : {r.get('total_tools')} total tools, "
              f"{r.get('galaxy_tools')} galaxy (live probe)")
    print(" license policy : " + ", ".join(f"{k}={v}" for k, v in cat["license_policy"].items()))
    top = list(md["licenses"].items())[:8]
    print(" top licenses   : " + ", ".join(f"{k}={v}" for k, v in top))
    print("=" * 66)


def main(argv: list[str]) -> int:
    data = collect(registry_probe="--registry" in argv)
    if "--json" in argv:
        print(json.dumps(data, indent=1, ensure_ascii=False))
    else:
        print_report(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
