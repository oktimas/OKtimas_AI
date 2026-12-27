"""Master list of every repository requested in OKTIMAS integration work.

Two explicit sources are preserved, never silently renumbered:
* canonical previous list: memory-bank/FEATURES_87_LIST.md (87 rows, 62 unique)
* exact current list 41-62: brain.repo41_62_integration.REPOSITORIES

Duplicates are kept in source history but removed from the sequential work list.
No license is inferred and no full upstream verification is claimed.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List

from brain.repo41_62_integration import REPOSITORIES as CURRENT_41_62
from brain.wave_h_101_120 import WAVE_H_101_120
from brain.wave_h_101_120 import tool_key as wave_h_tool_key

BASE = Path(__file__).resolve().parents[1]
CANONICAL_PREVIOUS = BASE / "memory-bank" / "FEATURES_87_LIST.md"


def _canonical_previous() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    try:
        text = CANONICAL_PREVIOUS.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return rows
    for line in text.splitlines():
        match = re.match(r"^\|\s*(\d+(?:-\d+)?)\s*\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*$", line)
        if not match:
            continue
        number, owner_repo, group = match.groups()
        owner_repo = owner_repo.strip()
        group = group.strip()
        # Skip duplicate placeholder rows; keep source truth in source file.
        if owner_repo.startswith("(dup") or "dup #" in group:
            continue
        repo_name = re.sub(r"\s+\(dup #[^)]+\)", "", owner_repo).strip()
        # Extract exact owner/repo token; skip non-repo notes.
        repo_match = re.search(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo_name)
        if not repo_match:
            continue
        slug = repo_match.group(0)
        rows.append({
            "source": "memory-bank/FEATURES_87_LIST.md",
            "source_number": number,
            "name": slug.split("/", 1)[1],
            "slug": slug,
            "repo": f"https://github.com/{slug}",
            "group": group,
            "original_label": owner_repo,
        })
    return rows


def _dedupe(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    output: List[Dict[str, Any]] = []
    seen = {}
    for row in rows:
        slug = row["slug"].lower().removesuffix(".git")
        if slug in seen:
            seen[slug].setdefault("aliases", []).append(row)
            seen[slug].setdefault("also_in", []).append(row["source"])
            continue
        clean = dict(row)
        clean["slug"] = slug
        clean["repo"] = f"https://github.com/{slug}"
        clean["also_in"] = [row["source"]]
        output.append(clean)
        seen[slug] = clean
    return output


def all_requested_repos() -> List[Dict[str, Any]]:
    """Return one deduplicated sequential list, honest statuses, no invented repos."""
    rows = _canonical_previous()
    for repo in CURRENT_41_62:
        rows.append({
            "source": "exact current user list 41-62",
            "source_number": str(repo.number),
            "name": repo.name,
            "slug": repo.repo.removeprefix("https://github.com/").lower(),
            "repo": repo.repo,
            "group": repo.kind,
            "license": repo.license,
            "integration_style": repo.integration_style,
            "native_mapping": list(repo.native_mapping),
            "no_code_copy": repo.no_code_copy,
        })
    for repo in WAVE_H_101_120:
        rows.append({
            "source": "exact current user list 101-120",
            "source_number": str(repo.number),
            "name": repo.name,
            "slug": repo.repo.removeprefix("https://github.com/").lower(),
            "repo": repo.repo,
            "group": repo.kind,
            "license": repo.license,
            "integration_style": repo.integration_style,
            "native_mapping": list(repo.native_mapping),
            "no_code_copy": repo.no_code_copy,
            "upstream_python_package": repo.upstream_python_package,
            "upstream_server_required": repo.upstream_server_required,
            "notes": list(repo.notes),
            "license_url": repo.license_url,
            "wave_h_tool_key": wave_h_tool_key(repo),
            "license_verified": repo.license != "pending-verification",
        })
    merged = _dedupe(rows)
    for index, row in enumerate(merged, 1):
        row["sequential_number"] = index
        row["full_upstream_verified"] = False
        row["upstream_code_vendored"] = False
        row["external_network_requires_approval"] = True
        row["external_send_requires_approval"] = True
        row["license_requires_recheck"] = not bool(row.get("license_verified", False))
    return merged


def all_requested_repos_status() -> Dict[str, Any]:
    repos = all_requested_repos()
    current = [r for r in repos if r["source"] == "exact current user list 41-62"]
    canonical = [r for r in repos if r["source"] == "memory-bank/FEATURES_87_LIST.md"]
    wave_h = [r for r in repos if r["source"] == "exact current user list 101-120"]
    return {
        "ok": True,
        "total_deduplicated": len(repos),
        "canonical_previous_source_count": len(_canonical_previous()),
        "canonical_previous_unique_after_merge": len(canonical),
        "current_41_62_count": len(CURRENT_41_62),
        "current_41_62_in_merged": len(current),
        "wave_h_101_120_count": len(WAVE_H_101_120),
        "wave_h_101_120_in_merged": len(wave_h),
        "source_note": "Current 41-62 and Wave H 101-120 are separate from canonical numbering; duplicate slugs merged; no repo invented.",
        "repositories": repos,
    }


def tool_all_requested_repos(op: str = "list") -> Dict[str, Any]:
    try:
        if (op or "list").strip().lower() in {"status", "check"}:
            status = all_requested_repos_status()
            status.pop("repositories", None)
            return status
        return all_requested_repos_status()
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
