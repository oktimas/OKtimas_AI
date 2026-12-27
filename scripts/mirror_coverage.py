#!/usr/bin/env python3
"""Authoritative coverage: which canon repos are actually usable locally?

Answers the question with git, not with directory names:

  covered   - a checkout exists AND `git rev-parse HEAD` succeeds
  empty     - a checkout exists but the working tree has no files
  broken    - .git exists but HEAD is unreadable (interrupted clone)
  missing   - no directory (or a directory with no .git)

Writes COVERAGE.json (machine) and MISSING.txt (the list to work through).

Usage:
    python scripts/mirror_coverage.py
    python scripts/mirror_coverage.py --json-only
    python scripts/mirror_coverage.py --list-missing
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPECS = os.path.join(REPO_ROOT, "brain", "data", "empire_specs.json")
DEFAULT_DEST = r"D:\OKTIMAS_REPOS"


def dir_name(slug: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", slug.replace("/", "__"))[:120]


def load_canon(specs_path: str | None = None) -> list[dict]:
    path = specs_path or SPECS
    rows = json.load(open(path, encoding="utf-8"))
    out, seen = [], set()
    for r in rows:
        slug = str(r.get("slug") or "").strip()
        if "/" not in slug or slug in seen:
            continue
        seen.add(slug)
        out.append({
            "slug": slug,
            "domain": r.get("domain") or "general",
            "license": r.get("license") or "unverified",
            "link_status": r.get("link_status") or "unchecked",
        })
    out.sort(key=lambda r: r["slug"])
    return out


def git_head(path: str, timeout: int = 20) -> str:
    try:
        p = subprocess.run(
            ["git", "-c", "core.protectNTFS=false", "rev-parse", "--short", "HEAD"],
            cwd=path, capture_output=True, text=True, timeout=timeout,
            stdin=subprocess.DEVNULL,
        )
        return (p.stdout or "").strip() if p.returncode == 0 else ""
    except (subprocess.TimeoutExpired, OSError):
        return ""


def has_files(path: str, cap: int = 200) -> bool:
    n = 0
    for _root, _dirs, files in os.walk(path):
        n += len(files)
        if n:
            return True
        if n >= cap:
            break
    return False


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--specs", default="", help="measure against a frozen canon snapshot")
    ap.add_argument("--dest", default=DEFAULT_DEST)
    ap.add_argument("--archives", default=os.environ.get("OKTIMAS_REPO_ARCHIVES", r"F:\AGENT_ARCHIVES"),
                    help="archive mirror root (one tar.gz per repo); '' to disable")
    ap.add_argument("--json-only", action="store_true")
    ap.add_argument("--list-missing", action="store_true", help="print slugs only")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    canon = load_canon(args.specs or None)
    archive_dir = args.archives if args.archives else ""
    archived_names: set[str] = set()
    archive_roots = [r.strip() for r in str(archive_dir).split(",") if r.strip()]
    used_roots = []
    for root in archive_roots:
        if os.path.isdir(root):
            archived_names |= {f[:-7] for f in os.listdir(root) if f.endswith(".tar.gz")}
            used_roots.append(root)
    archive_dir = ",".join(used_roots)

    # Three independent questions, because they have different answers:
    #   git_valid - working git checkout (.git + HEAD)
    #   code_only - code on disk, no usable .git
    #   archived  - repo exists as a tar.gz in the archive mirror
    # Anything that is readable OR archived counts as present for the agent.
    buckets: dict[str, list[dict]] = {
        "covered": [], "code_only": [], "archived": [], "empty": [], "broken": [], "missing": [],
    }

    for i, rec in enumerate(canon, 1):
        path = os.path.join(args.dest, dir_name(rec["slug"]))
        entry = {**rec, "path": path}
        has_dir = os.path.isdir(path)
        has_git = has_dir and os.path.isdir(os.path.join(path, ".git"))
        files = has_files(path) if has_dir else False
        head = git_head(path) if has_git else ""
        in_archive = dir_name(rec["slug"]) in archived_names

        if has_git and head and files:
            entry["head"] = head
            buckets["covered"].append(entry)
        elif files:
            buckets["code_only"].append(entry)
        elif in_archive:
            buckets["archived"].append(entry)
        elif has_git and not head:
            entry["has_files"] = files
            buckets["broken"].append(entry)
        elif has_dir:
            buckets["empty"].append(entry)
        else:
            buckets["missing"].append(entry)
        if not args.quiet and i % 250 == 0:
            print(f"  {i}/{len(canon)}  {[(k, len(v)) for k, v in buckets.items()]}", flush=True)

    total = len(canon)
    covered = len(buckets["covered"])
    code_only = len(buckets["code_only"])
    archived = len(buckets["archived"])
    readable = covered + code_only
    present = readable + archived

    if args.list_missing:
        for rec in buckets["missing"] + buckets["broken"] + buckets["empty"]:
            print(rec["slug"])
        return 0

    payload = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dest": args.dest,
        "archives": archive_dir,
        "canon_total": total,
        "present": present,
        "present_percent": round(present / total * 100, 2) if total else 0.0,
        "readable": readable,
        "readable_percent": round(readable / total * 100, 2) if total else 0.0,
        "archived": archived,
        "git_valid": covered,
        "git_valid_percent": round(covered / total * 100, 2) if total else 0.0,
        "counts": {k: len(v) for k, v in buckets.items()},
        "todo": [
            {"slug": r["slug"], "state": state, "domain": r["domain"]}
            for state, key in (("missing", "missing"), ("broken", "broken"), ("empty", "empty"))
            for r in buckets[key]
        ],
        "repos": buckets,
    }

    out_json = os.path.join(args.dest, "COVERAGE.json")
    try:
        with open(out_json, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=1, ensure_ascii=False)
    except OSError as exc:
        print(f"WARN: {out_json} not written ({exc})")

    out_txt = os.path.join(args.dest, "MISSING.txt")
    try:
        with open(out_txt, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(f"# canon repos without local code - generated {payload['generated']}\n")
            fh.write(f"# readable {readable}/{total} ({payload['readable_percent']}%), "
                     f"git-valid {covered}/{total}\n")
            for state in ("missing", "broken", "empty"):
                rows = buckets[state]
                fh.write(f"\n## {state} ({len(rows)})\n")
                for r in rows:
                    fh.write(f"{r['slug']}\n")
    except OSError as exc:
        print(f"WARN: {out_txt} not written ({exc})")

    if args.json_only:
        print(json.dumps(payload["counts"]))
    else:
        print()
        print(f"canon       : {total}")
        print(f"present     : {present}  ({payload['present_percent']}%)   <- checkout ya archive")
        print(f"  readable  : {readable}  ({payload['readable_percent']}%)   code on disk")
        print(f"    git-valid: {covered}  ({payload['git_valid_percent']}%)")
        print(f"    code-only: {code_only}")
        print(f"  archived  : {archived}   tar.gz in {archive_dir or '(none)'}")
        for k in ("missing", "broken", "empty"):
            print(f"  {k:<9}: {len(buckets[k])}")
        print(f"to fetch    : {len(payload['todo'])}")
        print(f"report      : {out_json}")
        print(f"list        : {out_txt}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
