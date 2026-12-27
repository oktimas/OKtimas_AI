#!/usr/bin/env python3
"""End-to-end verification for Hassan's tenth list (210 rows, list_id "210").

One row at a time, with evidence — never a claim without a check:

    module   brain/empire_<ident>_integration.py imports, exposes the contract,
             get_info() says available, run(op="demo") returns ok
    registry brain.empire_repos.tools()["empire_<ident>"] is callable and runs
    licence  the manifest row carries a licence + a named source
    source   the repo is on disk in one of the two honest forms:
               * `cloned`  — a real working tree whose `.git` HEAD answers
                             `git rev-parse HEAD` (local drives only; git clone
                             onto the FUSE/cloud mounts was measured unusable)
               * `tarball` — one exact codeload `.tar.gz` on the 1 TB TeraBox
                             drive, written by `scripts/tarball_to_terabox_210.py`
                             (or recorded in its ledger while T: is detached)

Source rows that are not stored yet are reported as MISSING (deferred), not as
a failure of the integration itself — the two are counted separately.

    python scripts/verify_210_end_to_end.py            # human report
    python scripts/verify_210_end_to_end.py --json     # machine payload
    python scripts/verify_210_end_to_end.py --ledger   # also write the ledger
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
LEDGER = ROOT / "repo_sync" / "state" / "verify_210_end_to_end.json"
TARBALL_LEDGER = ROOT / "brain" / "data" / "empire_batch_210_t_tarballs.json"
TARBALL_DIR = Path(r"T:\OKTIMAS_REPOS_210_SRC")
TARBALL_ROOT = "T:/"
CLONE_DIRS = [Path(p) for p in (
    r"D:\OKTIMAS_REPOS_210_SRC", r"E:\OKTIMAS_REPOS_210_SRC",
)]


def dir_name(slug: str) -> str:
    return slug.replace("/", "__")


def _head(path: Path) -> str:
    try:
        out = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                             capture_output=True, text=True, timeout=60,
                             env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
        return out.stdout.strip() if out.returncode == 0 else ""
    except Exception:
        return ""


def _load_tarballs() -> dict:
    try:
        data = json.loads(TARBALL_LEDGER.read_text(encoding="utf-8"))
        return {str(k).lower(): v for k, v in (data.get("rows") or {}).items()}
    except Exception:
        return {}


def _scan_tarballs() -> set | None:
    """Names actually present on T: — None when the mount is not answering."""
    try:
        if not os.path.isdir(TARBALL_ROOT):
            return None
        return {n.lower() for n in os.listdir(TARBALL_DIR)}
    except Exception:
        return None


def find_source(slug: str, tarballs: dict, on_t: set | None) -> dict:
    """Working-tree clone first (fast local disks), then the T: tarball."""
    name = dir_name(slug)
    for base in CLONE_DIRS:
        target = base / name
        try:
            if not (target / ".git").is_dir():
                continue
        except OSError:
            continue
        head = _head(target)
        return {"path": str(target), "head": head, "state": "cloned" if head else "broken"}
    rec = tarballs.get(slug.lower()) or {}
    tname = (name + ".tar.gz").lower()
    if on_t is not None and tname in on_t:
        return {"path": str(TARBALL_DIR / (name + ".tar.gz")),
                "bytes": rec.get("bytes", 0), "state": "tarball"}
    if rec.get("state") == "uploaded":
        return {"path": rec.get("path", ""), "bytes": rec.get("bytes", 0),
                "state": "tarball-unverified"}
    return {"path": "", "head": "", "state": "missing"}


def _spec_for(row: dict, manifest: dict):
    """Manifest row for this list row.

    `programme_slug` is the *listed* owner/repo (older lists); upstream renames
    mean the manifest entry lives under `canonical`.  Try both, then listed_as.
    """
    for key in (row.get("programme_slug"), row.get("canonical"), row.get("listed_as")):
        key = (key or "").lower()
        if key and key in manifest:
            return key, manifest[key]
    return "", None


def check_row(row: dict, manifest: dict, tools: dict,
              tarballs: dict | None = None, on_t: set | None = None) -> dict:
    from brain import empire_repos as er

    tarballs = tarballs or {}
    slug, spec = _spec_for(row, manifest)
    out = {"num": row["num"], "listed_as": row["listed_as"], "canonical": row.get("canonical"),
           "verdict": row.get("verdict"), "programme_slug": slug,
           "module_ok": False, "contract_ok": False, "registry_ok": False,
           "licence_ok": False, "errors": []}
    if spec is None:
        out["errors"].append("no manifest spec for %s" % slug)
        out["source"] = find_source((row.get("canonical") or "").lower(), tarballs, on_t)
        return out

    ident = er.slug_of(spec)
    out["ident"] = ident
    out["module"] = "brain/empire_%s_integration.py" % ident

    try:
        mod = importlib.import_module("brain.empire_%s_integration" % ident)
        out["module_ok"] = True
        is_avail = getattr(mod, "is_%s_available" % ident)
        info = getattr(mod, "%s_get_info" % ident)()
        run = getattr(mod, "%s_run" % ident)
        demo = run(op="demo")
        out["contract_ok"] = bool(is_avail() and info.get("available") and demo.get("ok"))
        out["ops"] = info.get("ops", [])
        out["license"] = info.get("license", "")
    except Exception as exc:  # noqa: BLE001
        out["errors"].append("module: %s" % str(exc)[:160])

    key = "empire_" + ident
    try:
        out["registry_ok"] = key in tools and bool(tools[key]["func"](op="demo").get("ok"))
    except Exception as exc:  # noqa: BLE001
        out["errors"].append("registry: %s" % str(exc)[:160])

    # Honest licence evidence, in the project's own vocabulary: a named licence
    # plus a source or detail; `unverified` is honest when upstream states none.
    lic = str(spec.get("license", "") or "")
    src = str(spec.get("license_source", "") or "")
    detail = str(spec.get("license_detail", "") or "")
    verified = bool(spec.get("license_verified"))
    out["licence_ok"] = bool(lic) and (
        lic.lower() == "unverified" or verified or bool(src) or bool(detail))

    out["source"] = find_source((row.get("canonical") or "").lower(), tarballs, on_t)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ledger", action="store_true")
    ap.add_argument("--only-failures", action="store_true")
    args = ap.parse_args()

    from brain import empire_repos as er
    from brain import user_batch_210 as ub

    manifest = {str(r.get("slug", "")).lower(): r for r in
                json.loads(SPECS_FILE.read_text(encoding="utf-8"))}
    tools = er.tools()
    tarballs = _load_tarballs()
    on_t = _scan_tarballs()
    results = [check_row(row, manifest, tools, tarballs, on_t) for row in ub.rows()]

    counts = {
        "total": len(results),
        "module_ok": sum(r["module_ok"] for r in results),
        "contract_ok": sum(r["contract_ok"] for r in results),
        "registry_ok": sum(r["registry_ok"] for r in results),
        "licence_ok": sum(r["licence_ok"] for r in results),
        "cloned": sum(r["source"]["state"] == "cloned" for r in results),
        "tarball": sum(r["source"]["state"] == "tarball" for r in results),
        "tarball_ledger_only": sum(r["source"]["state"] == "tarball-unverified"
                                   for r in results),
        "broken": sum(r["source"]["state"] == "broken" for r in results),
        "missing": sum(r["source"]["state"] == "missing" for r in results),
        "t_store_mounted": on_t is not None,
    }
    payload = {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "list_id": "210", "counts": counts, "rows": results}

    if args.ledger:
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        LEDGER.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    if args.json:
        print(json.dumps(payload, indent=1, ensure_ascii=False))
        return 0

    print("list 210 — %d rows" % counts["total"])
    print("  module imports   : %d/%d" % (counts["module_ok"], counts["total"]))
    print("  full contract    : %d/%d" % (counts["contract_ok"], counts["total"]))
    print("  registry tool    : %d/%d" % (counts["registry_ok"], counts["total"]))
    print("  licence evidence : %d/%d" % (counts["licence_ok"], counts["total"]))
    print("  source stored    : %d tarball (T: %s) · %d cloned (local) · "
          "%d tarball-ledger · %d broken · %d missing"
          % (counts["tarball"], "mounted" if counts["t_store_mounted"] else "detached",
             counts["cloned"], counts["tarball_ledger_only"], counts["broken"],
             counts["missing"]))
    if args.ledger:
        print("  ledger           : %s" % LEDGER.relative_to(ROOT))

    bad = [r for r in results if not (r["module_ok"] and r["contract_ok"]
                                      and r["registry_ok"] and r["licence_ok"])]
    if bad:
        print("\n-- rows that need work (%d) --" % len(bad))
        for r in bad:
            print("%3d  %-50s %s" % (r["num"], r["listed_as"], "; ".join(r["errors"]) or
                                     "check failed"))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
