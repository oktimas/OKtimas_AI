#!/usr/bin/env python3
"""Audit Hassan's seventh list (#1-#920) against what OKTIMAS already contains.

Truth check, no guesses.  For every row of
``brain/data/empire_user_list_920.txt`` it answers:

    in_manifest   the slug is already a row of brain/data/empire_specs.json
    has_module    brain/empire_<id>_integration.py exists
    cloned        a clone exists under any sync root (D:\\OKTIMAS_REPOS by default,
                  F:\\OKTIMAS_REPOS as overflow, plus workspace repos/external/)

and finally writes the *gap* — the repos this list adds that OKTIMAS does not
have yet — to ``repo_sync/targets/new_920.txt`` in the wave format used by
``scripts/repo_sync_manager.py``.

Usage:
    python scripts/audit_lesson_920.py
    python scripts/audit_lesson_920.py --json repo_sync/state/audit_920.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_920.txt"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BRAIN = ROOT / "brain"
WAVE_OUT = ROOT / "repo_sync" / "targets" / "new_920.txt"
SYNC_ROOTS = [Path(r"D:\OKTIMAS_REPOS"), Path(r"F:\OKTIMAS_REPOS")]


def parse_list() -> list[dict]:
    rows: list[dict] = []
    for raw in LIST_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        while len(parts) < 3:
            parts.append("")
        rows.append({"num": int(parts[0]), "slug": parts[1], "flag": parts[2]})
    return rows


def clone_index() -> dict[str, str]:
    """normalized 'owner__repo' -> path, for every sync root that exists."""
    idx: dict[str, str] = {}
    for root in SYNC_ROOTS:
        if not root.is_dir():
            continue
        try:
            for child in root.iterdir():
                if child.is_dir():
                    idx.setdefault(child.name.lower(), str(child))
        except OSError:
            continue
    for extra in ("repos", "external", "external_clones"):
        base = ROOT / extra
        if base.is_dir():
            for child in base.iterdir():
                if child.is_dir():
                    idx.setdefault(child.name.lower(), str(child))
    return idx


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", help="write the full audit here")
    args = ap.parse_args()

    rows = parse_list()
    manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    by_slug = {str(s.get("slug", "")).lower(): s for s in manifest if isinstance(s, dict)}
    clones = clone_index()
    module_names = [p.name for p in BRAIN.glob("empire_*_integration.py")]

    report = []
    new_rows = []
    for row in rows:
        slug = row["slug"]
        if slug == "-":
            report.append({**row, "status": "no-repo"})
            continue
        key = slug.lower()
        spec = by_slug.get(key)
        owner, _, repo = slug.partition("/")
        clone_dir = f"{owner}__{repo}".lower()
        module = BRAIN / f"empire_{key.replace('/', '__').replace('-', '_').replace('.', '_')}_integration.py"
        has_mod = _module_exists(module, repo, module_names)
        entry = {
            **row,
            "in_manifest": bool(spec),
            "manifest_domain": (spec or {}).get("domain", ""),
            "manifest_license": (spec or {}).get("license", ""),
            "has_module": has_mod,
            "clone_path": clones.get(clone_dir, ""),
        }
        if spec:
            entry["status"] = "already-integrated"
        elif entry["clone_path"]:
            entry["status"] = "cloned-only"
        else:
            entry["status"] = "new"
            new_rows.append(row)
        report.append(entry)

    stats = {
        "rows": len(report),
        "repo_rows": sum(1 for r in report if r["slug"] != "-"),
        "already_in_manifest": sum(1 for r in report if r.get("in_manifest")),
        "with_module": sum(1 for r in report if r.get("has_module")),
        "cloned_only": sum(1 for r in report if r.get("status") == "cloned-only"),
        "new": sum(1 for r in report if r.get("status") == "new"),
        "flagged_q": sum(1 for r in report if r.get("flag") == "q"),
        "no_repo": sum(1 for r in report if r["slug"] == "-"),
    }

    WAVE_OUT.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Hassan list #920 — repos OKTIMAS does not have yet (%d)" % len(new_rows), ""]
    for row in new_rows:
        slug = row["slug"]
        url = f"https://github.com/{slug}" if _is_github(slug) else _other_url(slug)
        lines.append(f"{row['num']}|{slug}|{url}|flag={row['flag'] or '-'}")
    WAVE_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps(stats, indent=2))
    print(f"wave written: {WAVE_OUT} ({len(new_rows)} repos)")
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"audit written: {args.json}")

    print("\n-- already in manifest (first 40) --")
    shown = 0
    for r in report:
        if r.get("in_manifest"):
            print(f"  {r['num']:>3} {r['slug']:<45} {r['manifest_domain']}")
            shown += 1
            if shown >= 40:
                break
    return 0


def _module_exists(module: Path, repo: str, names: list[str]) -> bool:
    """True when the exact generated module or a repo-name match already exists."""
    want = module.name
    if want in names:
        return True
    token = repo.lower().replace("-", "_").replace(".", "")
    token = "".join(ch for ch in token if ch.isalnum() or ch == "_")
    if len(token) < 4:
        return False
    return any(token in n for n in names)


def _is_github(slug: str) -> bool:
    return "/" in slug


def _other_url(slug: str) -> str:
    # gitlab-hosted rows (petsc, slepc, tao, scotch, nektar, gpaw, libxc, remmina)
    gitlab_owners = {"petsc", "slepc", "scotch", "nektar", "gpaw", "libxc", "Remmina", "telemac"}
    if slug.split("/")[0] in gitlab_owners:
        return f"https://gitlab.com/{slug}"
    return f"https://github.com/{slug}"


if __name__ == "__main__":
    sys.exit(main())
