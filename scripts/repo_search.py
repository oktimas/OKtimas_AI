#!/usr/bin/env python3
"""Offline search across the local agent-repo mirror.

Cloning 1050 repositories is only useful if something can *find* the right one.
This builds a compact index (README text + names + top-level layout + canon
metadata) and answers queries without any network access.

Index location: D:\\OKTIMAS_REPOS\\SEARCH_INDEX.json  (~2 MB, rebuilt on demand)

Usage:
    python scripts/repo_search.py --rebuild
    python scripts/repo_search.py "graph rag"
    python scripts/repo_search.py "sandbox isolation" --limit 5 --json
    python scripts/repo_search.py --show langchain-ai/langgraph
    python scripts/repo_search.py --stats

Ranking: a small TF-IDF over README text, plus weighted boosts for matches in
the repository name, the canon domain, and top-level directory names. No
external dependencies; the index is plain JSON so it can be inspected or diffed.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from datetime import datetime, timezone

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPECS = os.path.join(REPO_ROOT, "brain", "data", "empire_specs.json")
DEFAULT_DEST = r"D:\OKTIMAS_REPOS"
INDEX_FILE = "SEARCH_INDEX.json"

README_NAMES = ("README.md", "readme.md", "README.rst", "README", "README.txt", "SKILL.md")
STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "are", "you", "your", "not",
    "can", "will", "our", "use", "using", "used", "into", "than", "then", "them",
    "have", "has", "was", "were", "its", "it's", "all", "any", "but", "how", "what",
    "which", "when", "who", "why", "also", "more", "most", "such", "some", "only",
    "over", "under", "about", "they", "their", "there", "these", "those", "his", "her",
}
TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_+#.-]{2,}")


def tokens(text: str) -> list[str]:
    return [t for t in TOKEN_RE.findall(text.lower()) if t not in STOPWORDS]


def read_readme(path: str, limit: int = 6000) -> str:
    for name in README_NAMES:
        fp = os.path.join(path, name)
        if os.path.isfile(fp):
            try:
                with open(fp, encoding="utf-8", errors="ignore") as fh:
                    return fh.read(limit)
            except OSError:
                return ""
    return ""


def strip_markdown(text: str) -> str:
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[#*_>`|]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def load_canon() -> dict[str, dict]:
    try:
        rows = json.load(open(SPECS, encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    out = {}
    for r in rows:
        slug = str(r.get("slug") or "").strip()
        if "/" in slug:
            out[slug] = r
    return out


def dir_name(slug: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", slug.replace("/", "__"))[:120]


def build(dest: str, verbose: bool = False) -> dict:
    canon = load_canon()
    repos: dict[str, dict] = {}
    df: dict[str, int] = {}

    entries = []
    for slug in sorted(canon):
        path = os.path.join(dest, dir_name(slug))
        if not os.path.isdir(os.path.join(path, ".git")):
            continue
        entries.append((slug, path))

    for i, (slug, path) in enumerate(entries, 1):
        spec = canon.get(slug, {})
        readme_raw = read_readme(path)
        body = strip_markdown(readme_raw)
        try:
            top = sorted(
                d for d in os.listdir(path)
                if os.path.isdir(os.path.join(path, d)) and not d.startswith(".")
            )[:40]
        except OSError:
            top = []
        toks = tokens(body + " " + " ".join(top) + " " + slug)
        tf: dict[str, int] = {}
        for t in toks:
            tf[t] = tf.get(t, 0) + 1
        for t in tf:
            df[t] = df.get(t, 0) + 1
        repos[slug] = {
            "slug": slug,
            "path": path,
            "domain": spec.get("domain") or "general",
            "license": spec.get("license") or "unverified",
            "summary": (spec.get("summary") or "")[:300],
            "lead": body[:320],
            "top": top,
            "tf": tf,
            "terms": len(toks),
        }
        if verbose and i % 100 == 0:
            print(f"  indexed {i}/{len(entries)}", flush=True)

    payload = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dest": dest,
        "repos": repos,
        "df": df,
        "count": len(repos),
    }
    out = os.path.join(dest, INDEX_FILE)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False)
    return payload


def load_index(dest: str) -> dict | None:
    fp = os.path.join(dest, INDEX_FILE)
    if not os.path.isfile(fp):
        return None
    try:
        with open(fp, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def search(index: dict, query: str, limit: int = 10) -> list[dict]:
    """Rank repos for a query.

    Multi-term queries are AND-first: a repo that matches EVERY term always
    outranks one that matches only some, because otherwise a common word like
    "agent" swamps a rare and meaningful one like "injection". If the strict
    result set is smaller than `limit`, partial matches are appended and flagged
    with `partial: True` so the caller can tell them apart.
    """
    repos = index["repos"]
    df = index["df"]
    n = max(1, index["count"])
    q_terms = tokens(query)
    if not q_terms:
        return []
    q_terms = list(dict.fromkeys(q_terms))  # de-dupe, keep order
    phrase = " ".join(q_terms)

    idf = {t: math.log((n + 1) / (df.get(t, 0) + 1)) + 1.0 for t in q_terms}
    need = set(q_terms)

    strict, partial = [], []
    for slug, rec in repos.items():
        score = 0.0
        matched = []
        name_l = slug.lower()
        domain_l = (rec.get("domain") or "").lower()
        top_l = " ".join(rec.get("top") or []).lower()
        lead_l = (rec.get("lead") or "").lower()

        for t in q_terms:
            tf = rec["tf"].get(t, 0)
            if tf:
                score += (1.0 + math.log(tf)) * idf[t]
                matched.append(t)
            if t in name_l:
                score += 3.0 * idf[t]
            if t in domain_l:
                score += 1.5 * idf[t]
            if t in top_l:
                score += 0.8 * idf[t]

        if score <= 0:
            continue
        if phrase and phrase in lead_l:
            score += 5.0 * sum(idf.values()) / len(idf)
        score *= 1.0 + min(0.25, rec["terms"] / 4000.0)

        hit = {"score": round(score, 3), "matched": sorted(set(matched)), **rec}
        if need.issubset(set(matched)):
            strict.append(hit)
        else:
            hit["partial"] = True
            hit["missing"] = sorted(need - set(matched))
            partial.append(hit)

    strict.sort(key=lambda h: -h["score"])
    partial.sort(key=lambda h: (-len(h["matched"]), -h["score"]))
    hits = strict[:limit]
    if len(hits) < limit:
        hits += partial[: limit - len(hits)]
    return hits


def cmd_stats(index: dict) -> None:
    from collections import Counter

    repos = index["repos"]
    dom = Counter(r["domain"] for r in repos.values())
    print(f"index       : {index['count']} repos")
    print(f"generated   : {index['generated']}")
    print(f"dest        : {index['dest']}")
    print(f"vocabulary  : {len(index['df']):,} distinct terms")
    print("\nby domain:")
    for d, c in dom.most_common(12):
        print(f"  {d:<26} {c}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Search the local agent-repo mirror")
    ap.add_argument("query", nargs="*", help="search terms")
    ap.add_argument("--dest", default=DEFAULT_DEST)
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--rebuild", action="store_true")
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--show", metavar="SLUG", help="print one repo's record")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    if not os.path.isdir(args.dest):
        print(f"FAIL: mirror not found: {args.dest}")
        return 1

    index = None
    if args.rebuild:
        if not args.quiet:
            print(f"indexing {args.dest} ...")
        index = build(args.dest, verbose=not args.quiet)
        if not args.quiet:
            print(f"wrote {os.path.join(args.dest, INDEX_FILE)} ({index['count']} repos)")

    if index is None:
        index = load_index(args.dest)
    if index is None:
        print("FAIL: no index yet — run with --rebuild first")
        return 1

    if args.stats:
        cmd_stats(index)
        return 0

    if args.show:
        rec = index["repos"].get(args.show)
        if not rec:
            print(f"FAIL: not in index: {args.show}")
            return 1
        if args.json:
            print(json.dumps(rec, indent=2, ensure_ascii=False))
        else:
            print(f"slug    : {rec['slug']}")
            print(f"path    : {rec['path']}")
            print(f"domain  : {rec['domain']}   license: {rec['license']}")
            if rec["summary"]:
                print(f"summary : {rec['summary'][:200]}")
            if rec["top"]:
                print(f"top     : {', '.join(rec['top'][:14])}")
            if rec["lead"]:
                print(f"lead    : {rec['lead'][:400]}")
        return 0

    query = " ".join(args.query).strip()
    if not query:
        if args.rebuild:
            # nothing to search — the rebuild itself was the requested action
            cmd_stats(index)
            return 0
        ap.print_help()
        return 2

    hits = search(index, query, args.limit)
    if args.json:
        print(json.dumps({"query": query, "hits": hits}, indent=2, ensure_ascii=False))
        return 0 if hits else 3

    if not hits:
        print(f"no matches for: {query}")
        return 3

    strict = [h for h in hits if not h.get("partial")]
    loose = [h for h in hits if h.get("partial")]

    print(f'query: "{query}"  ({len(hits)} hit(s), scored over {index["count"]} repos)')
    if not strict:
        print("  note: no repo matches every term, so these are PARTIAL matches")
    print()
    for h in hits:
        tag = "" if not h.get("partial") else f"  [partial: no {'/'.join(h.get('missing') or [])}]"
        print(f"  {h['score']:>7.2f}  {h['slug']}   [{h['domain']}]{tag}")
        lead = h["lead"][:150]
        if lead:
            print(f"           {lead}")
    if loose and strict:
        print(f"\n  ({len(strict)} exact, {len(loose)} partial)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
