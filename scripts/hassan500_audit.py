#!/usr/bin/env python3
"""Audit Hassan's 2026-12-19 list (500 repos) against what OKTIMAS already has.

Truth sources (read-only):
  repo_sync/targets/hassan_500_2026-12-19.txt   the list itself
  brain/empire_<ident>_integration.py           native integration modules
  repo_sync/state/disk_inventory.json           every known clone root
  repo_sync/state/upstream_ledger.json          upstream licence + size + status
  brain/data/empire_specs.json                  spec rows (domain, module_ident)

Writes:
  docs/HASSAN_500_AUDIT_2026-12-19.json
  docs/HASSAN_500_AUDIT_2026-12-19.md
  repo_sync/targets/hassan_500_missing_clones.txt

    python scripts/hassan500_audit.py
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST = ROOT / "repo_sync" / "targets" / "hassan_500_2026-12-19.txt"
INV = ROOT / "repo_sync" / "state" / "disk_inventory.json"
UPSTREAM = ROOT / "repo_sync" / "state" / "upstream_ledger.json"
SPECS = ROOT / "brain" / "data" / "empire_specs.json"
BRAIN = ROOT / "brain"
TOOLS = ROOT / "tools"
SKILLS = ROOT / "skills"
OUT_JSON = ROOT / "docs" / "HASSAN_500_AUDIT_2026-12-19.json"
OUT_MD = ROOT / "docs" / "HASSAN_500_AUDIT_2026-12-19.md"
OUT_MISSING = ROOT / "repo_sync" / "targets" / "hassan_500_missing_clones.txt"

RE_URL = re.compile(r"github\.com[/:]([^/\s]+)/([^/\s#?]+)", re.I)


def ident_of(slug: str) -> str:
    """Same rule as brain.empire_repos.slug_of (no module_ident override here)."""
    ident = re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")[:60]
    if not ident or ident[0].isdigit():
        ident = "r" + ident
    return ident


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def read_list() -> list[str]:
    slugs: list[str] = []
    seen = set()
    for line in LIST.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = RE_URL.search(line)
        if not m:
            continue
        slug = f"{m.group(1)}/{m.group(2)}".replace(".git", "")
        if slug.lower() not in seen:
            seen.add(slug.lower())
            slugs.append(slug)
    return slugs


def main() -> int:
    slugs = read_list()
    inv = load_json(INV, {})
    by_slug = {k.lower(): v for k, v in (inv.get("by_slug") or {}).items()}
    by_name = {k.lower(): v for k, v in (inv.get("by_repo_name") or {}).items()}
    upstream = (load_json(UPSTREAM, {}).get("repos") or {})
    upstream = {k.lower(): v for k, v in upstream.items()}

    # module_ident overrides from specs (a renamed repo may own the module).
    overrides: dict[str, str] = {}
    for row in load_json(SPECS, []) or []:
        if isinstance(row, dict) and row.get("slug") and row.get("module_ident"):
            overrides[str(row["slug"]).lower()] = str(row["module_ident"])

    rows = []
    for slug in slugs:
        owner, name = slug.split("/", 1)
        key = slug.lower()
        ident = ident_of(slug)
        mod_path = BRAIN / f"empire_{ident}_integration.py"
        if not mod_path.exists() and key in overrides:
            ident = overrides[key]
            mod_path = BRAIN / f"empire_{ident}_integration.py"
        has_module = mod_path.exists()

        clone = by_slug.get(key)
        if not clone:
            # by_repo_name maps name -> slug, keep the inventory record when known
            alt = by_name.get(name.lower())
            if isinstance(alt, dict):
                clone = alt
            elif isinstance(alt, str):
                clone = by_slug.get(alt.lower()) or {"slug": alt}
        has_clone = bool(clone)

        # any tool / skill named after the repo?
        tool_hits = sorted(p.name for p in TOOLS.glob(f"*{name.lower().replace('-', '_')}*") if p.is_file())
        skill_hits = sorted(p.name for p in SKILLS.glob(f"*{name.lower()}*") if p.is_dir())

        up = upstream.get(key) or {}
        rows.append({
            "n": len(rows) + 1,
            "slug": slug,
            "ident": ident,
            "module": has_module,
            "module_path": str(mod_path.relative_to(ROOT)) if has_module else None,
            "cloned": has_clone,
            "clone_dir": (clone or {}).get("dir"),
            "clone_root": (clone or {}).get("root"),
            "tools": tool_hits[:5],
            "skills": skill_hits[:5],
            "upstream_status": up.get("status"),
            "license": up.get("license"),
            "size_kb": up.get("size_kb"),
            "default_branch": up.get("default_branch"),
        })

    c = Counter()
    for r in rows:
        c["total"] += 1
        c["module"] += int(r["module"])
        c["cloned"] += int(r["cloned"])
        c["both"] += int(r["module"] and r["cloned"])
        c["module_only"] += int(r["module"] and not r["cloned"])
        c["clone_only"] += int(r["cloned"] and not r["module"])
        c["neither"] += int(not r["module"] and not r["cloned"])
        c["tool_or_skill"] += int(bool(r["tools"] or r["skills"]))

    missing_clone = [r["slug"] for r in rows if not r["cloned"]]
    missing_module = [r["slug"] for r in rows if not r["module"]]

    payload = {
        "list": str(LIST.relative_to(ROOT)),
        "repos": len(rows),
        "counts": dict(c),
        "missing_clones": missing_clone,
        "missing_modules": missing_module,
        "rows": rows,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    OUT_MISSING.write_text("\n".join(missing_clone) + ("\n" if missing_clone else ""), encoding="utf-8")

    lines = [
        "# OKTIMAS — Hassan 500 List Audit (2026-12-19)",
        "",
        "Auto-generated by `scripts/hassan500_audit.py` — do not hand-edit.",
        "",
        "## Totals",
        "",
        f"- Repos in list: **{c['total']}**",
        f"- Native integration module present: **{c['module']}/{c['total']}**",
        f"- Cloned somewhere known: **{c['cloned']}/{c['total']}**",
        f"- Module + clone (fully done): **{c['both']}**",
        f"- Module only (clone missing): **{c['module_only']}**",
        f"- Clone only (module missing): **{c['clone_only']}**",
        f"- Neither (real work): **{c['neither']}**",
        "",
        "## Still to clone",
        "",
    ]
    lines += [f"- `{s}`" for s in missing_clone] or ["_none_"]
    lines += ["", "## Still to integrate (no native module)", ""]
    lines += [f"- `{s}`" for s in missing_module] or ["_none_"]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(
        f"[audit] total={c['total']} module={c['module']} cloned={c['cloned']} "
        f"both={c['both']} module_only={c['module_only']} "
        f"clone_only={c['clone_only']} neither={c['neither']}"
    )
    print(f"[audit] -> {OUT_MD.name}, {OUT_JSON.name}, {OUT_MISSING.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
