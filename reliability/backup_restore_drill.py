#!/usr/bin/env python
"""Mission #48 — Backup / restore drill.

Default drill is SAFE: it builds a temporary sandbox, writes canaries, zips
them, corrupts them, restores from the zip, and compares SHA256 checksums.
It never touches the real working tree.

Real restore is intentionally NOT automated. A real snapshot restore can
overwrite Hassan's uncommitted work, so this module returns a plan and refuses
to execute unless an explicit, out-of-band approval workflow is used.

Usage:
    python -B -m reliability.backup_restore_drill simulate
    python -B -m reliability.backup_restore_drill plan --root .
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import tempfile
import time
import zipfile
from typing import Any, Dict, List, Optional

CANARIES = ("notes.txt", "config.json", "data/state.json")


def preferred_tmp() -> Optional[str]:
    """Use D: tmp when available (C: was tight in this project)."""
    candidate = r"D:\opencode_tmp"
    return candidate if os.path.isdir(candidate) else None


def _checksum(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _write(path: str, content: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)


def simulate(root: Optional[str] = None,
             backup_path: Optional[str] = None,
             canaries: Optional[List[str]] = None) -> Dict[str, Any]:
    """Non-destructive round-trip drill inside a temp sandbox."""
    owns_root = root is None
    root_abs = os.path.abspath(root or tempfile.mkdtemp(
        prefix="oktimas_drill_", dir=preferred_tmp()))
    os.makedirs(root_abs, exist_ok=True)
    names = list(canaries or CANARIES)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    backup = os.path.abspath(backup_path or os.path.join(
        os.path.dirname(root_abs), f"oktimas_drill_backup_{stamp}.zip"))
    os.makedirs(os.path.dirname(backup) or ".", exist_ok=True)

    before: Dict[str, str] = {}
    for rel in names:
        path = os.path.join(root_abs, rel)
        _write(path, f"OKTIMAS-DRILL-CANARY::{rel}::{stamp}\n")
        before[rel] = _checksum(path)

    with zipfile.ZipFile(backup, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel in names:
            zf.write(os.path.join(root_abs, rel), rel)

    for rel in names:
        _write(os.path.join(root_abs, rel), "CORRUPTED-BY-DRILL\n")

    with zipfile.ZipFile(backup, "r") as zf:
        zf.extractall(root_abs)

    after = {rel: _checksum(os.path.join(root_abs, rel)) for rel in names}
    matched = before == after
    return {
        "mode": "simulated_sandbox",
        "root": root_abs,
        "backup_path": backup,
        "canaries": names,
        "before": before,
        "after": after,
        "checksums_match": matched,
        "status": "passed_simulation" if matched else "failed_simulation",
        "owns_root": owns_root,
        "note": "Simulation proves the drill logic only, NOT real restore.",
    }


def cleanup_simulated(report: Dict[str, Any]) -> None:
    """Remove only paths this module created in ``simulate``."""
    if report.get("owns_root"):
        shutil.rmtree(report.get("root", ""), ignore_errors=True)
    backup = report.get("backup_path", "")
    tmp_dir = preferred_tmp() or tempfile.gettempdir()
    if backup and os.path.isabs(backup) and os.path.dirname(backup) == tmp_dir:
        try:
            os.remove(backup)
        except OSError:
            pass


def real_drill_plan(root: str) -> Dict[str, Any]:
    """Print a manual, approval-gated plan. Executes nothing."""
    root_abs = os.path.abspath(root)
    unsafe_roots = {os.path.abspath(os.sep), os.path.abspath("C:\\")}
    if root_abs in unsafe_roots:
        return {
            "status": "blocked",
            "reason": "refusing OS/root directory",
            "root": root_abs,
        }
    stamp = time.strftime("%Y%m%d_%H%M%S")
    return {
        "status": "planned_not_executed",
        "root": root_abs,
        "reason": ("Real restore can overwrite uncommitted work. "
                   "Run manually with Hassan's explicit approval."),
        "steps": [
            f"python -B tools/snapshot.py save 'phase5-drill-pre-{stamp}'",
            "python -B tools/snapshot.py list  # record snapshot number",
            f"create canary file in {root_abs} and record SHA256",
            "python -B tools/snapshot.py restore <n>  # APPROVAL REQUIRED",
            "verify canary SHA256 and record evidence log",
        ],
        "approved": False,
    }


def execute_real_drill(root: str, approved: bool = False,
                       confirm_token: str = "") -> Dict[str, Any]:
    """Hard gate: automated real restore stays disabled by design."""
    plan = real_drill_plan(root)
    if plan["status"] == "blocked":
        return plan
    if not approved or not confirm_token.startswith("RESTORE-DRILL-"):
        return {
            "status": "blocked",
            "root": plan["root"],
            "reason": ("needs approved=True and an out-of-band "
                       "RESTORE-DRILL-<date> token"),
            "plan": plan,
        }
    return {
        "status": "blocked_by_design",
        "root": plan["root"],
        "reason": ("Automated real restore is disabled. Follow the approved "
                   "manual runbook; never overwrite live work silently."),
    }


def write_report(report: Dict[str, Any], path: str) -> str:
    target = os.path.abspath(path)
    os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
    with open(target, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    return target


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="backup-restore-drill")
    sub = ap.add_subparsers(dest="cmd")
    sim = sub.add_parser("simulate", help="safe temp-sandbox drill")
    sim.add_argument("--report", default="")
    sim.add_argument("--keep", action="store_true")
    plan = sub.add_parser("plan", help="manual real-drill plan (no execution)")
    plan.add_argument("--root", default=".")
    plan.add_argument("--report", default="")
    args = ap.parse_args(argv)

    if args.cmd == "simulate":
        report = simulate()
        print(json.dumps({
            "mode": report["mode"],
            "status": report["status"],
            "checksums_match": report["checksums_match"],
            "root": report["root"],
            "backup_path": report["backup_path"],
        }, ensure_ascii=False, indent=2))
        if args.report:
            print("REPORT:", write_report(report, args.report))
        if not args.keep:
            cleanup_simulated(report)
        return 0 if report["checksums_match"] else 1
    if args.cmd == "plan":
        report = real_drill_plan(args.root)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if args.report:
            print("REPORT:", write_report(report, args.report))
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
