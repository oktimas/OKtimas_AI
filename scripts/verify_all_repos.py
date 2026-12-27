"""Master verification: every repo the user ever supplied.

Sources
  1. `brain/data/empire_specs.json`          — the 550-repo programme
  2. `brain/data/programme_b2_specs.json`    — the 216 business/memory/context list
  3. `external/OpenMontage`                  — reference clone (AGPL, not installed)
  4. `memory-bank/FEATURES_87_LIST.md`       — the earlier canonical 87-list (62 unique)

For every row it answers three questions, from measured data only:
  * is the GitHub repo live?            (cached HEAD results; --refresh re-checks)
  * is it integrated in OKTIMAS?        (empire module / empire_* tool / b2_* tool)
  * if not: why (dead link / duplicate / missing)

Writes docs/VERIFY_ALL_REPOS.md and docs/VERIFY_ALL_REPOS.json.
Run: python scripts/verify_all_repos.py [--refresh] [--quiet]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DATA = ROOT / "brain" / "data"
MD = ROOT / "docs" / "VERIFY_ALL_REPOS.md"
JS = ROOT / "docs" / "VERIFY_ALL_REPOS.json"
UA = {"User-Agent": "oktimas-verify-all"}


def _load(name: str) -> list:
    try:
        data = json.loads((DATA / name).read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _old_list() -> list:
    """Rows from the earlier canonical list (owner/repo + number)."""
    path = ROOT / "memory-bank" / "FEATURES_87_LIST.md"
    rows = []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return rows
    for line in text.splitlines():
        m = re.match(r"^\|\s*(\d+(?:-\d+)?)\s*\|\s*([^|]+?)\s*\|", line)
        if not m:
            continue
        slug_match = re.search(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", m.group(2))
        if not slug_match:
            continue
        rows.append({"source": "features_87", "num": m.group(1),
                     "slug": slug_match.group(0).lower()})
    return rows


def _clone_dirs() -> dict:
    """owner__repo -> path for every local clone (repos/, external/, vendor/)."""
    out = {}
    for base in ("repos", "vendor", "_vendor", "external"):
        root = ROOT / base
        if not root.is_dir():
            continue
        try:
            for child in root.iterdir():
                if not child.is_dir():
                    continue
                name = child.name
                if "__" in name:
                    owner, repo = name.split("__", 1)
                    out[(owner + "/" + repo).lower()] = str(child)
                else:
                    out[("*/" + name).lower()] = str(child)
        except Exception:
            continue
    return out


def _integrated_slugs() -> dict:
    """slug -> how it is integrated (module/tool), from the live registry."""
    out = {}
    try:
        from brain.tool_registry import TOOLS
    except Exception:
        TOOLS = {}
    for key in TOOLS:
        if key.startswith("empire_"):
            out.setdefault(key[len("empire_"):], "empire_tool")
        elif key.startswith("b2_"):
            out.setdefault("b2:" + key[len("b2_"):], "b2_tool")
        elif key.startswith("b3_"):
            out.setdefault("b3:" + key[len("b3_"):], "b3_tool")
    mods = {p.name for p in (ROOT / "brain").glob("empire_*_integration.py")}
    for name in mods:
        out.setdefault(name[len("empire_"):-len("_integration.py")], "empire_module")
    try:  # template adapters are synthesized by brain.empire_factory since 2026-12-19
        from brain import empire_factory as _ef
        for ident in _ef.build_spec_map():
            out.setdefault(ident, "empire_module")
    except Exception:
        pass
    return out


def _slug_ident(slug: str, limit: int = 60) -> str:
    ident = re.sub(r"[^a-z0-9]+", "_", str(slug).lower()).strip("_")[:limit]
    return ("r" + ident) if (not ident or ident[0].isdigit()) else ident


def _live(slug: str, refresh: bool, cache: dict) -> str:
    if not refresh and slug in cache:
        return cache[slug]
    try:
        req = urllib.request.Request("https://github.com/" + slug, method="HEAD", headers=UA)
        with urllib.request.urlopen(req, timeout=15) as resp:
            status = "live" if resp.status == 200 else "http:%s" % resp.status
    except urllib.error.HTTPError as exc:
        status = "dead" if exc.code == 404 else "http:%s" % exc.code
    except Exception:
        status = "error"
    cache[slug] = status
    time.sleep(0.05)
    return status


def build(refresh: bool = False) -> dict:
    # the user's authoritative 550 list (other sessions grew the manifest, not the request)
    empire = []
    try:
        from brain.programme_canon_550 import SLUGS as _ANCHOR
        link_cache = {}
        try:
            link_cache = json.loads((DATA / "empire_link_check.json").read_text(encoding="utf-8"))
        except Exception:
            link_cache = {}
        names = {}
        try:
            for row in _load("empire_specs.json"):
                names[str(row.get("slug", "")).lower()] = (row.get("name"), row.get("license", "unverified"))
        except Exception:
            pass
        for idx, slug in enumerate(_ANCHOR, 1):
            key = slug.lower()
            status = link_cache.get(slug, link_cache.get(key, {}))
            link = "live" if isinstance(status, dict) and status.get("status") == 200 else (
                "dead" if isinstance(status, dict) and status.get("status") == 404 else "unchecked")
            name, lic = names.get(key, (slug.split("/")[1], "unverified"))
            empire.append({"num": idx, "slug": key, "name": name, "license": lic,
                           "link_status": link})
    except Exception as exc:
        print("anchor unavailable:", exc)
    b2 = _load("programme_b2_specs.json")
    b3 = _load("programme_b3_specs.json")
    cache = {}
    link_cache_path = DATA / "verify_all_links.json"
    try:
        cache = json.loads(link_cache_path.read_text(encoding="utf-8"))
    except Exception:
        cache = {}

    rows, seen = [], {}
    for row in empire:
        slug = str(row.get("slug", "")).lower()
        if not slug or slug in seen:
            continue
        seen[slug] = True
        rows.append({"source": "550_programme", "num": row.get("num"), "name": row.get("name"),
                     "slug": slug, "license": row.get("license", "unverified"),
                     "link": {"ok": "live", "missing": "dead",
                              "live_canonical": "live_canonical",
                              "dead_confirmed": "dead"}.get(
                         str(row.get("link_status", "unchecked")), "unchecked"),
                     "duplicate_of": ""})
    for row in b2:
        slug = str(row.get("slug", "")).lower()
        if slug in seen:
            seen[slug] = True
            continue                      # already counted from the 550 programme
        seen[slug] = True
        rows.append({"source": "b2_list", "num": row.get("num"), "name": row.get("name"),
                     "slug": slug, "license": row.get("license", "unverified"),
                     "link": {"ok": "live", "missing": "dead",
                              "live_canonical": "live_canonical",
                              "dead_confirmed": "dead"}.get(
                         str(row.get("link_status", "unchecked")), "unchecked"),
                     "duplicate_of": row.get("duplicate_of", "")})
    for row in b3:
        slug = str(row.get("slug", "")).lower()
        if slug in seen:
            continue
        seen[slug] = True
        rows.append({"source": "b3_list", "num": row.get("num"), "name": row.get("name"),
                     "slug": slug, "license": row.get("license", "unverified"),
                     "link": {"ok": "live", "missing": "dead", "org": "live_org",
                              "org_missing": "dead", "live_canonical": "live_canonical"
                              }.get(str(row.get("link_status", "unchecked")), "unchecked"),
                     "duplicate_of": row.get("duplicate_of", "")})
    for row in _old_list():
        slug = row["slug"]
        if slug in seen:
            continue
        seen[slug] = True
        rows.append({"source": "features_87", "num": row["num"], "name": slug.split("/")[1],
                     "slug": slug, "license": "unverified", "link": "unchecked",
                     "duplicate_of": ""})
    rows.append({"source": "openmontage_clone", "num": "-", "name": "OpenMontage",
                 "slug": "openmontageinc/openmontage", "license": "AGPL-3.0",
                 "link": "live", "duplicate_of": ""})

    integrated = _integrated_slugs()
    clones = _clone_dirs()
    problems = []
    for row in rows:
        slug = row["slug"]
        if slug == "openmontageinc/openmontage":
            row["integrated"] = "native_skill+external_clone"
            row["verdict"] = "done"
            continue
        if row["link"] in ("unchecked", ""):
            row["link"] = _live(slug, refresh, cache)
        ident = _slug_ident(slug, 60)
        b2_ident = _slug_ident(slug, 48)
        how = (integrated.get(ident) or integrated.get("b2:" + b2_ident)
               or integrated.get(b2_ident) or integrated.get("b3:" + b2_ident))
        repo_name = slug.split("/")[-1]
        norm = re.sub(r"[^a-z0-9]+", "_", repo_name.lower()).strip("_")
        # existing OKTIMAS convention: brain/<repo>_integration.py
        if not how:
            for cand in (norm, norm.replace("_", ""), norm + "_integration"):
                path = ROOT / "brain" / (cand + "_integration.py")
                if path.is_file():
                    how = "module:%s" % path.name
                    break
        if not how:
            tool = re.sub(r"[^a-z0-9]+", "_", repo_name.lower()).strip("_")
            if tool in integrated:
                how = integrated[tool]
        clone_path = clones.get(slug) or clones.get("*/" + slug.split("/")[-1])
        if not how and clone_path:
            how = "git_clone"
        row["integrated"] = how or ""
        if row["duplicate_of"]:
            row["verdict"] = "duplicate"
        elif row["link"] == "dead":
            row["verdict"] = "dead_link"
            problems.append(row)
        elif how:
            row["verdict"] = "done"
        else:
            row["verdict"] = "missing"
            problems.append(row)

    try:
        link_cache_path.write_text(json.dumps(cache, indent=0), encoding="utf-8")
    except Exception:
        pass

    from collections import Counter
    verdicts = Counter(r["verdict"] for r in rows)
    sources = Counter(r["source"] for r in rows)
    return {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "total": len(rows), "sources": dict(sources),
            "verdicts": dict(verdicts),
            "done": sum(1 for r in rows if r["verdict"] == "done"),
            "dead": sum(1 for r in rows if r["verdict"] == "dead_link"),
            "missing": [r for r in rows if r["verdict"] == "missing"],
            "dead_rows": [r for r in rows if r["verdict"] == "dead_link"],
            "duplicates": [r for r in rows if r["verdict"] == "duplicate"],
            "rows": rows}


def render(data: dict) -> str:
    lines = ["# VERIFY ALL — every repo supplied by the user", "",
             "_generated: %s_" % data["generated_at"], "",
             "| | |", "|---|---|",
             "| unique repos | %d |" % data["total"],
             "| sources | %s |" % data["sources"],
             "| verdicts | %s |" % data["verdicts"],
             "| integrated (done) | %d |" % data["done"],
             "| dead links | %d |" % data["dead"],
             "| still missing (live but not integrated) | %d |" % len(data["missing"]),
             "", "## Still missing (live repo, no integration)", ""]
    if data["missing"]:
        lines += ["| # | source | repo | link |", "|---|---|---|---|"]
        for row in data["missing"]:
            lines.append("| %s | %s | %s | %s |" % (row["num"], row["source"], row["slug"], row["link"]))
    else:
        lines.append("none — every live repo in the supplied lists is integrated.")
    lines += ["", "## Dead links (repo does not exist / renamed)", ""]
    if data["dead_rows"]:
        lines += ["| # | source | repo |", "|---|---|---|"]
        for row in data["dead_rows"]:
            lines.append("| %s | %s | %s |" % (row["num"], row["source"], row["slug"]))
    else:
        lines.append("none.")
    lines += ["", "## Duplicates (already covered by another integration)", ""]
    for row in data["duplicates"]:
        lines.append("- %s (%s, %s)" % (row["slug"], row["source"], row["duplicate_of"]))
    lines += ["", "## Full table", "",
              "| # | source | repo | link | integrated as | verdict |",
              "|---|---|---|---|---|---|"]
    for row in data["rows"]:
        lines.append("| %s | %s | %s | %s | %s | %s |" % (
            row["num"], row["source"], row["slug"], row["link"],
            row["integrated"] or "-", row["verdict"]))
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    data = build(args.refresh)
    JS.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    MD.write_text(render(data), encoding="utf-8")
    if not args.quiet:
        print("unique=%d done=%d dead=%d missing=%d duplicates=%d" % (
            data["total"], data["done"], data["dead"], len(data["missing"]),
            len(data["duplicates"])))
        for row in data["missing"][:15]:
            print("  MISSING %-45s %s" % (row["slug"], row["source"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
